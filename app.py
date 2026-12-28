import hmac
import os
import secrets
from datetime import date

from flask import Flask, abort, flash, redirect, render_template, request, session, url_for

import benchmark
import db
import seed
from dsa import Queue, Record, Registry, Stack, bubble_sort, insertion_sort, linear_search, normalize

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY") or secrets.token_hex(32)

db.init()
seed.seed_if_empty()
registry, deleted, claims = Registry(), Stack(), Queue()
for item in db.load("deleted=0", "id"):
    registry.add(item)
for item in db.load("deleted>0", "deleted"):
    deleted.push(item)
for row in db.run("SELECT id, record_id, claimant, proof FROM claims WHERE state='pending' ORDER BY id")[1]:
    claims.enqueue(row)


@app.before_request
def protect():
    session.setdefault("token", secrets.token_hex(16))
    if request.method == "POST" and request.form.get("token") != session["token"]:
        abort(400)


def require_reviewer():
    if not session.get("reviewer"):
        abort(403)


def find(record_id):
    return registry.by_id.get(record_id) or abort(404)


@app.route("/")
def index():
    mode, term = request.args.get("mode", "name"), request.args.get("q", "").strip()
    order = request.args.get("sort", "")
    records, note = list(registry.records), ""
    if term and mode in ("name", "category"):
        records, count = linear_search(registry.records, mode, term)
        note = f"Linear search: {count} comparisons"
    elif term and mode == "id":
        record = registry.by_id.get(int(term)) if term.isdecimal() else None
        records, note = [record] if record else [], "Hash lookup by id"
    elif term:
        records, note = list(registry.by_name.get(normalize(term)) or []), "Hash lookup by exact name"
    if order:
        field, method = ("date" if order.startswith("date") else "name"), order.split("-")[-1]
        sorter = bubble_sort if method == "bubble" else insertion_sort
        records, count = sorter(records, lambda r: normalize(getattr(r, field)))
        note += f" | {method} sort: {count} comparisons"
    match = registry.by_id.get(request.args.get("match", 0, type=int))
    matches = registry.suggest(match) if match and match.type == "lost" else []
    return render_template("index.html", records=records, note=note, match=match, matches=matches, last=deleted.peek())


@app.route("/add", methods=["GET", "POST"])
@app.route("/edit/<int:record_id>", methods=["GET", "POST"])
def form(record_id=None):
    record = None
    if record_id:
        require_reviewer()
        record = find(record_id)
    if request.method == "POST":
        names = ("name", "category", "description", "location", "date", "type")
        values = [request.form.get(n, "").strip() for n in names]
        try:
            date.fromisoformat(values[4])
            valid = all(values) and values[5] in ("lost", "found")
        except ValueError:
            valid = False
        if not valid:
            flash("Fill in every field with a valid date and type.")
            return redirect(request.path)
        if record:
            registry.update(record, zip(names, values))
            db.save(record)
        else:
            values.append("open")
            registry.add(Record(db.insert(values), *values))
        flash("Record saved.")
        return redirect(url_for("index"))
    return render_template("form.html", record=record)


@app.post("/delete/<int:record_id>")
def delete(record_id):
    require_reviewer()
    find(record_id)
    deleted.push(registry.delete(record_id))
    db.run("UPDATE records SET deleted=(SELECT MAX(deleted)+1 FROM records) WHERE id=?", (record_id,))
    flash("Record deleted. You can undo this.")
    return redirect(url_for("index"))


@app.post("/undo")
def undo():
    require_reviewer()
    record = deleted.pop()
    if record:
        registry.add(record)
        db.run("UPDATE records SET deleted=0 WHERE id=?", (record.id,))
    flash("Record restored." if record else "Nothing to undo.")
    return redirect(url_for("index"))


@app.post("/claim/<int:record_id>")
def claim(record_id):
    record = find(record_id)
    who, proof = request.form.get("claimant", "").strip(), request.form.get("proof", "").strip()
    if record.type != "found" or record.status != "open" or not who or not proof:
        flash("A claim needs an open found item, your name and proof.")
    else:
        claim_id = db.run("INSERT INTO claims (record_id, claimant, proof) VALUES (?,?,?)", (record_id, who, proof))[0]
        claims.enqueue((claim_id, record_id, who, proof))
        flash("Claim added to the review queue.")
    return redirect(url_for("index"))


@app.route("/claims", methods=["GET", "POST"])
def review():
    password = os.environ.get("REVIEWER_PASSWORD")
    if request.method == "POST" and "password" in request.form:
        if password and hmac.compare_digest(request.form["password"].encode(), password.encode()):
            session["reviewer"] = True
        else:
            flash("Wrong password, or REVIEWER_PASSWORD is not set.")
        return redirect(url_for("review"))
    front = claims.peek()
    record = registry.by_id.get(front[1]) if front else None
    if request.method == "POST":
        require_reviewer()
        if front and request.form.get("claim") == str(front[0]):
            approved = request.form.get("decision") == "approve" and record is not None and record.status == "open"
            if approved:
                record.status = "returned"
                db.save(record)
            claims.dequeue()
            db.run("UPDATE claims SET state=? WHERE id=?", ("approved" if approved else "rejected", front[0]))
            flash("Claim approved." if approved else "Claim rejected.")
        return redirect(url_for("review"))
    queue = list(claims.items) if session.get("reviewer") else []
    return render_template("claims.html", queue=queue, record=record)


@app.post("/logout")
def logout():
    session.pop("reviewer", None)
    flash("Signed out.")
    return redirect(url_for("review"))


@app.route("/performance")
def performance():
    undo_depth = 0
    node = deleted.top
    while node:
        undo_depth += 1
        node = node.next
    return render_template(
        "performance.html",
        rows=benchmark.run(),
        total_records=registry.records.size,
        pending_claims=claims.items.size,
        undo_depth=undo_depth,
    )

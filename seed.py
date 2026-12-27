import random

import db

ITEMS = (("Black Wallet", "Accessories"), ("Water Bottle", "Accessories"), ("Scientific Calculator", "Electronics"), ("USB Drive", "Electronics"), ("Wireless Earbuds", "Electronics"), ("ID Card", "Documents"), ("Lab Record", "Books"), ("Data Structures Textbook", "Books"), ("Blue Umbrella", "Accessories"), ("Room Keys", "Keys"))
PLACES = ("Library", "Canteen", "CSE Lab", "Auditorium", "Bus Stop", "Sports Ground")


def seed_if_empty():
    if db.run("SELECT COUNT(*) FROM records")[1][0][0]:
        return
    rng = random.Random(42)
    for i in range(59):
        name, category = ITEMS[i % len(ITEMS)]
        kind = "lost" if rng.random() < 0.5 else "found"
        db.insert((name, category, f"Synthetic sample {i + 1}", rng.choice(PLACES), f"2026-12-{rng.randint(1, 26):02d}", kind, "open"))
    db.insert(("Violin", "Instruments", "No-match sample", "Auditorium", "2026-12-20", "lost", "open"))
    found = db.run("SELECT id FROM records WHERE type='found' ORDER BY id LIMIT 2")[1]
    for record_id, who in ((found[0][0], "Sample Student A"), (found[0][0], "Sample Student B"), (found[1][0], "Sample Student C")):
        db.run("INSERT INTO claims (record_id, claimant, proof) VALUES (?,?,?)", (record_id, who, "Synthetic proof"))

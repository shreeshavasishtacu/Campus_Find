import os
import sqlite3

from dsa import FIELDS, Record

PATH = os.environ.get("DATABASE_PATH", "campusfind.db")


def run(sql, args=()):
    connection = sqlite3.connect(PATH)
    with connection:
        cursor = connection.execute(sql, args)
        rows = cursor.fetchall()
    connection.close()
    return cursor.lastrowid, rows


def init():
    run("CREATE TABLE IF NOT EXISTS records (id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT, category TEXT, description TEXT, location TEXT, date TEXT, type TEXT, status TEXT, deleted INTEGER DEFAULT 0)")
    run("CREATE TABLE IF NOT EXISTS claims (id INTEGER PRIMARY KEY AUTOINCREMENT, record_id INTEGER, claimant TEXT, proof TEXT, state TEXT DEFAULT 'pending')")


def load(where, order):
    rows = run(f"SELECT {','.join(FIELDS)} FROM records WHERE {where} ORDER BY {order}")[1]
    return [Record(*row) for row in rows]


def insert(values):
    return run(f"INSERT INTO records ({','.join(FIELDS[1:])}) VALUES (?,?,?,?,?,?,?)", values)[0]


def save(record):
    sets = ",".join(f"{field}=?" for field in FIELDS[1:])
    run(f"UPDATE records SET {sets} WHERE id=?", [getattr(record, f) for f in FIELDS[1:]] + [record.id])

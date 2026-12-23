import json
import os
import sqlite3
from contextlib import contextmanager
from pathlib import Path
import pika

DB = os.getenv("HOP_DB", str(Path(__file__).with_name("hop.db")))
PREFIX = os.getenv("HOP_PREFIX", "hoplib")
BOOKS = {"B01": ("Sistem Terdistribusi", 3), "B02": ("Basis Data", 2),
         "B03": ("Jaringan Komputer", 1), "B04": ("Algoritma", 0)}
MEMBERS = {"260631001": True, "260631002": True, "260631003": False}


@contextmanager
def database():
    db = sqlite3.connect(DB, timeout=10)
    db.row_factory = sqlite3.Row
    try:
        with db:
            yield db
    finally:
        db.close()


def init():
    with database() as db:
        db.execute("""CREATE TABLE IF NOT EXISTS loans(
            id TEXT PRIMARY KEY, npm TEXT, book TEXT, status TEXT DEFAULT 'Menunggu',
            reason TEXT, created TEXT DEFAULT CURRENT_TIMESTAMP, notified TEXT)""")


@contextmanager
def broker():
    params = pika.ConnectionParameters("127.0.0.1", socket_timeout=3,
                                       blocked_connection_timeout=5)
    conn = pika.BlockingConnection(params)
    try:
        ch = conn.channel()
        for role in ("validate", "notify"):
            ch.queue_declare(queue=PREFIX+"."+role, durable=True)
        ch.confirm_delivery()
        yield ch
    finally:
        if conn.is_open:
            conn.close()


def publish(ch, role, data):
    ch.basic_publish("", PREFIX+"."+role, json.dumps(data).encode(),
                     pika.BasicProperties(content_type="application/json",
                                          delivery_mode=2, message_id=data["id"]),
                     mandatory=True)
    print("SEND", role, data, flush=True)


def remaining(db, book):
    used = db.execute("SELECT count(*) FROM loans WHERE book=? AND status='Disetujui'",
                      (book,)).fetchone()[0]
    return BOOKS[book][1] - used


def validate(data):
    with database() as db:
        db.execute("BEGIN IMMEDIATE")
        row = db.execute("SELECT * FROM loans WHERE id=?", (data["id"],)).fetchone()
        if not row or any(row[k] != data[k] for k in ("npm", "book")):
            raise ValueError("Pesan tidak cocok")
        npm, book = row["npm"], row["book"]
        status, reason = row["status"], row["reason"]
        if status == "Menunggu":
            active = [r[0] for r in db.execute(
                "SELECT book FROM loans WHERE npm=? AND status='Disetujui'", (npm,))]
            status = "Ditolak"
            if npm not in MEMBERS:
                reason = "Anggota tidak terdaftar"
            elif not MEMBERS[npm]:
                reason = "Keanggotaan tidak aktif"
            elif book in active:
                reason = "Buku sedang Anda pinjam"
            elif len(active) >= 2:
                reason = "Batas dua pinjaman tercapai"
            elif remaining(db, book) <= 0:
                reason = "Stok habis"
            else:
                status, reason = "Disetujui", "Buku siap dibaca"
            db.execute("UPDATE loans SET status=?,reason=? WHERE id=?",
                       (status, reason, data["id"]))
        return dict(data, status=status, reason=reason)


def handle(ch, method, props, body):
    try:
        data = json.loads(body)
        print("RECV", method.routing_key, data, flush=True)
        if method.routing_key == PREFIX+".validate":
            publish(ch, "notify", validate(data))
        else:
            with database() as db:
                result = db.execute("""UPDATE loans SET notified=coalesce(notified,CURRENT_TIMESTAMP)
                    WHERE id=? AND status=? AND reason=? AND npm=? AND book=?""",
                    tuple(data[k] for k in ("id","status","reason","npm","book")))
                if not result.rowcount:
                    raise ValueError("Hasil tidak cocok")
    except (KeyError, TypeError, ValueError) as error:
        print("REJECT", error, flush=True)
        ch.basic_reject(method.delivery_tag, requeue=False)
        return
    ch.basic_ack(method.delivery_tag)

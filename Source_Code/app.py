import re
import sys
import time
import uuid
import pika
from flask import Flask, request, send_from_directory
from waitress import serve
import core

app = Flask(__name__, static_folder="frontend/out/_next", static_url_path="/_next")
app.config["MAX_CONTENT_LENGTH"] = 4096


@app.get("/")
def home():
    return send_from_directory(app.root_path + "/frontend/out", "index.html")


@app.get("/favicon.ico")
@app.get("/hoplib.svg")
def logo():
    return send_from_directory(app.root_path + "/frontend/out", "hoplib.svg")


@app.get("/api")
def state():
    with core.database() as db:
        db.execute("BEGIN")
        books = {k: [v[0], core.remaining(db,k)] for k,v in core.BOOKS.items()}
        active = db.execute("""SELECT book, substr(npm,-3) AS suffix, created
                               FROM loans WHERE status='Disetujui' ORDER BY rowid""")
        rows = db.execute("SELECT * FROM loans ORDER BY rowid DESC LIMIT 50")
        return {"books": books, "loans": [dict(r) for r in rows],
                "active": [dict(r) for r in active],
                "capacity": {k: v[1] for k,v in core.BOOKS.items()}}


@app.post("/api")
def submit():
    npm = request.form.get("npm","").strip()
    book = request.form.get("book","")
    if not re.fullmatch("[0-9]{9}", npm) or book not in core.BOOKS:
        return {"error":"Periksa NPM dan pilihan buku."}, 400
    data = dict(id=uuid.uuid4().hex, npm=npm, book=book)
    try:
        with core.broker() as ch:
            with core.database() as db:
                db.execute("INSERT INTO loans(id,npm,book) VALUES(?,?,?)",
                           (data["id"],npm,book))
            core.publish(ch,"validate",data)
    except pika.exceptions.AMQPError:
        with core.database() as db:
            db.execute("UPDATE loans SET status='Belum terkonfirmasi' WHERE id=? AND status='Menunggu'",
                       (data["id"],))
        return {"error":"Konfirmasi RabbitMQ gagal. Periksa broker dan riwayat."}, 503
    return data, 202


if __name__ == "__main__":
    core.init()
    role = sys.argv[1] if len(sys.argv)>1 else "web"
    if role == "web":
        print("HopLib http://127.0.0.1:8000", flush=True)
        serve(app,host="127.0.0.1",port=8000)
    elif role in ("validate","notify"):
        while True:
            try:
                with core.broker() as ch:
                    ch.basic_qos(prefetch_count=1)
                    ch.basic_consume(core.PREFIX+"."+role,core.handle)
                    print("READY",role,flush=True)
                    ch.start_consuming()
            except pika.exceptions.AMQPError as error:
                print("Koneksi ulang",repr(error),flush=True)
                time.sleep(3)
    else:
        sys.exit("Gunakan web, validate atau notify")

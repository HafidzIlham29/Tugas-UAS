import os
import socket
import sqlite3
from contextlib import contextmanager

from flask import Flask, jsonify, request

app = Flask(__name__)
DB_PATH = os.environ.get("DB_PATH", "kantin.db")
CONTAINER_ID = socket.gethostname()

# Status hanya boleh maju: Diterima -> Dimasak -> Siap Diambil
NEXT_STATUS = {"Diterima": "Dimasak", "Dimasak": "Siap Diambil"}


@contextmanager
def database():
    conn = sqlite3.connect(DB_PATH, timeout=10)
    conn.row_factory = sqlite3.Row
    try:
        with conn:
            yield conn
    finally:
        conn.close()


def init_db():
    with database() as db:
        db.execute("""CREATE TABLE IF NOT EXISTS menu (
            id INTEGER PRIMARY KEY, nama TEXT, harga INTEGER)""")
        db.execute("""CREATE TABLE IF NOT EXISTS orders (
            id INTEGER PRIMARY KEY AUTOINCREMENT, nama TEXT,
            menu_id INTEGER REFERENCES menu(id),
            jumlah INTEGER, status TEXT)""")
        db.executemany(
            "INSERT OR IGNORE INTO menu VALUES (?, ?, ?)",
            [(1, "Nasi Goreng", 15000), (2, "Mie Ayam", 12000), (3, "Es Teh", 4000)],
        )


def reply(data, code=200):
    return jsonify({"data": data, "container_id": CONTAINER_ID}), code


@app.after_request
def add_header(response):
    response.headers["X-Handled-By"] = CONTAINER_ID
    return response


@app.get("/health")
def health():
    return reply("OK")


@app.get("/menu")
def get_menu():
    with database() as db:
        rows = db.execute("SELECT * FROM menu").fetchall()
    return reply([dict(r) for r in rows])


@app.get("/orders")
def get_orders():
    with database() as db:
        rows = db.execute("""SELECT orders.*, menu.nama AS menu, menu.harga
            FROM orders JOIN menu ON menu.id = orders.menu_id""").fetchall()
    return reply([dict(r) for r in rows])


@app.post("/orders")
def create_order():
    body = request.get_json(silent=True)
    if not isinstance(body, dict):
        return reply("Data harus berupa JSON", 400)

    nama = body.get("nama")
    menu_id = body.get("menu_id")
    jumlah = body.get("jumlah")

    if not isinstance(nama, str) or not nama.strip():
        return reply("Nama wajib diisi", 400)
    if type(menu_id) is not int or not 1 <= menu_id <= 1000:
        return reply("menu_id tidak valid", 400)
    if type(jumlah) is not int or not 1 <= jumlah <= 20:
        return reply("Jumlah harus 1 sampai 20", 400)

    with database() as db:
        if not db.execute("SELECT 1 FROM menu WHERE id = ?", (menu_id,)).fetchone():
            return reply("Menu tidak ditemukan", 404)
        cur = db.execute(
            "INSERT INTO orders (nama, menu_id, jumlah, status) VALUES (?, ?, ?, ?)",
            (nama.strip(), menu_id, jumlah, "Diterima"),
        )
    return reply({"id": cur.lastrowid, "status": "Diterima"}, 201)


@app.put("/orders/<int:order_id>/status")
def update_status(order_id):
    body = request.get_json(silent=True)
    new_status = body.get("status") if isinstance(body, dict) else None

    with database() as db:
        row = db.execute("SELECT status FROM orders WHERE id = ?", (order_id,)).fetchone()
        if not row:
            return reply("Pesanan tidak ditemukan", 404)
        if new_status is None or new_status != NEXT_STATUS.get(row["status"]):
            return reply(f"Status '{row['status']}' tidak bisa diubah ke '{new_status}'", 400)
        db.execute("UPDATE orders SET status = ? WHERE id = ?", (new_status, order_id))
    return reply({"id": order_id, "status": new_status})


@app.delete("/orders/<int:order_id>")
def delete_order(order_id):
    with database() as db:
        cur = db.execute("DELETE FROM orders WHERE id = ?", (order_id,))
    if cur.rowcount == 0:
        return reply("Pesanan tidak ditemukan", 404)
    return reply("Pesanan dihapus")

# Hanya untuk mencoba di laptop, nanti tugas ini diambil Nginx
@app.get("/")
def home():
    return app.send_static_file("index.html")


app.static_folder = "../frontend"

init_db()

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
from flask import Flask, render_template, request, redirect, url_for
import sqlite3
import os
import qrcode
from datetime import datetime

app = Flask(__name__)
DB_NAME = "database.db"

# -------------------------
# DB初期化
# -------------------------
def get_db():
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_db()
    cur = conn.cursor()

    cur.execute("""
    CREATE TABLE IF NOT EXISTS drinks (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT,
        volume TEXT,
        category TEXT,
        image TEXT
    )
    """)

    cur.execute("""
    CREATE TABLE IF NOT EXISTS orders (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        customer_name TEXT,
        drink_id INTEGER,
        created_at TEXT
    )
    """)

    conn.commit()
    conn.close()

init_db()

# -------------------------
# オーダーページ
# -------------------------
@app.route("/", methods=["GET", "POST"])
def order():
    conn = get_db()
    cur = conn.cursor()

    if request.method == "POST":
        name = request.form["name"]
        drink_id = request.form["drink_id"]
        cur.execute(
            "INSERT INTO orders VALUES (NULL, ?, ?, ?)",
            (name, drink_id, datetime.now().strftime("%H:%M:%S"))
        )
        conn.commit()
        return "注文を受け付けました！"

    drinks = cur.execute("SELECT * FROM drinks").fetchall()
    conn.close()
    return render_template("order.html", drinks=drinks)

# -------------------------
# 管理ページ（注文一覧）
# -------------------------
@app.route("/admin")
def admin():
    conn = get_db()
    cur = conn.cursor()

    orders = cur.execute("""
    SELECT orders.id, customer_name, drinks.name, orders.created_at
    FROM orders
    JOIN drinks ON orders.drink_id = drinks.id
    ORDER BY orders.id DESC
    """).fetchall()

    drinks = cur.execute("SELECT * FROM drinks").fetchall()
    conn.close()
    return render_template("admin.html", orders=orders, drinks=drinks)

# -------------------------
# ドリンク追加
# -------------------------
@app.route("/admin/drink/add", methods=["GET", "POST"])
def drink_add():
    if request.method == "POST":
        name = request.form["name"]
        volume = request.form["volume"]
        category = request.form["category"]
        image = request.files["image"]

        filename = None
        if image and image.filename:
            os.makedirs("static/images", exist_ok=True)
            filename = image.filename
            image.save(f"static/images/{filename}")

        conn = get_db()
        cur = conn.cursor()
        cur.execute(
            "INSERT INTO drinks VALUES (NULL, ?, ?, ?, ?)",
            (name, volume, category, filename)
        )
        conn.commit()
        conn.close()
        return redirect(url_for("admin"))

    return render_template("drink_edit.html")

# -------------------------
# ドリンク削除
# -------------------------
@app.route("/admin/drink/delete/<int:id>")
def drink_delete(id):
    conn = get_db()
    cur = conn.cursor()
    cur.execute("DELETE FROM drinks WHERE id=?", (id,))
    conn.commit()
    conn.close()
    return redirect(url_for("admin"))

# -------------------------
# QRコード生成
# -------------------------
@app.route("/make_qr")
def make_qr():
    url = "http://127.0.0.1:5000/"
    os.makedirs("static/qrcode", exist_ok=True)
    img = qrcode.make(url)
    img.save("static/qrcode/order.png")
    return "QRコードを生成しました（static/qrcode/order.png）"

if __name__ == "__main__":
    app.run(debug=True)

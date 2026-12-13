from flask import Flask, request, jsonify, send_from_directory
from pathlib import Path
import sqlite3
import re

ROOT = Path(__file__).resolve().parent
DB_PATH = ROOT / "database" / "alwakeel.db"
STATIC_PATH = ROOT / "static"

app = Flask(__name__, static_folder=str(STATIC_PATH), static_url_path="")

def get_db():
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    with get_db() as conn:
        conn.executescript("""
        PRAGMA foreign_keys = ON;

        CREATE TABLE IF NOT EXISTS sellers (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            owner_name TEXT NOT NULL,
            store_name TEXT NOT NULL,
            phone TEXT NOT NULL,
            country TEXT NOT NULL CHECK(country IN ('اليمن','السعودية')),
            activity TEXT NOT NULL,
            status TEXT NOT NULL DEFAULT 'pending',
            created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
        );

        CREATE TABLE IF NOT EXISTS products (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            seller_id INTEGER,
            name TEXT NOT NULL,
            description TEXT DEFAULT '',
            price REAL NOT NULL DEFAULT 0,
            currency TEXT NOT NULL DEFAULT 'ر.س',
            category TEXT NOT NULL,
            image_url TEXT DEFAULT '',
            active INTEGER NOT NULL DEFAULT 1,
            created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (seller_id) REFERENCES sellers(id)
        );

        CREATE TABLE IF NOT EXISTS orders (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            customer_name TEXT NOT NULL,
            phone TEXT NOT NULL,
            country TEXT NOT NULL,
            address TEXT NOT NULL,
            total REAL NOT NULL DEFAULT 0,
            currency TEXT NOT NULL DEFAULT 'ر.س',
            status TEXT NOT NULL DEFAULT 'new',
            created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
        );

        CREATE TABLE IF NOT EXISTS order_items (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            order_id INTEGER NOT NULL,
            product_id INTEGER,
            product_name TEXT NOT NULL,
            quantity INTEGER NOT NULL DEFAULT 1,
            unit_price REAL NOT NULL,
            FOREIGN KEY (order_id) REFERENCES orders(id),
            FOREIGN KEY (product_id) REFERENCES products(id)
        );
        """)
        count = conn.execute("SELECT COUNT(*) FROM products").fetchone()[0]
        if count == 0:
            demo = [
                ("هاتف ذكي", "هاتف تجريبي للعرض", 250, "ر.س", "إلكترونيات", "📱"),
                ("سماعات لاسلكية", "سماعات تجريبية", 80, "ر.س", "إلكترونيات", "🎧"),
                ("ساعة ذكية", "ساعة تجريبية", 120, "ر.س", "إلكترونيات", "⌚"),
                ("قميص رجالي", "ملابس تجريبية", 50, "ر.س", "ملابس", "👕"),
                ("أثاث منزلي", "أثاث تجريبي", 180, "ر.س", "منزل", "🪑"),
                ("إكسسوارات سيارة", "منتج تجريبي", 90, "ر.س", "سيارات", "🚗"),
                ("مواد غذائية", "منتج تجريبي", 35, "ر.س", "غذائيات", "🛒"),
                ("خدمات تصميم", "خدمة تجريبية", 100, "ر.س", "خدمات", "💻"),
            ]
            conn.executemany(
                "INSERT INTO products(name,description,price,currency,category,image_url) VALUES(?,?,?,?,?,?)",
                demo
            )

@app.get("/")
def home():
    return send_from_directory(STATIC_PATH, "index.html")

@app.get("/api/products")
def products():
    with get_db() as conn:
        rows = conn.execute("""
            SELECT id,name,description,price,currency,category,image_url
            FROM products WHERE active=1 ORDER BY id DESC
        """).fetchall()
    return jsonify([dict(row) for row in rows])

@app.post("/api/sellers")
def create_seller():
    data = request.get_json(silent=True) or {}
    fields = ["owner_name", "store_name", "phone", "country", "activity"]
    values = {key: str(data.get(key, "")).strip() for key in fields}
    if any(not values[key] for key in fields):
        return jsonify({"ok": False, "message": "يرجى تعبئة جميع الحقول."}), 400
    if values["country"] not in ("اليمن", "السعودية"):
        return jsonify({"ok": False, "message": "الدولة غير صحيحة."}), 400
    if len(values["phone"]) < 7 or len(values["phone"]) > 20:
        return jsonify({"ok": False, "message": "تحقق من رقم التواصل."}), 400

    with get_db() as conn:
        cur = conn.execute("""
            INSERT INTO sellers(owner_name,store_name,phone,country,activity)
            VALUES(?,?,?,?,?)
        """, tuple(values[key] for key in fields))
        seller_id = cur.lastrowid
    return jsonify({"ok": True, "seller_id": seller_id,
                    "message": "تم حفظ طلب الانضمام بنجاح، وسيبقى قيد المراجعة."}), 201

@app.get("/api/health")
def health():
    return jsonify({"ok": True, "database": "connected"})

if __name__ == "__main__":
    init_db()
    print("AL WAKEEL is running at http://127.0.0.1:5000")
    app.run(host="0.0.0.0", port=5000, debug=False)

"""
generate_data.py
-----------------
Creates medical_inventory.db (SQLite) with realistic sample data for a
hospital pharmacy: suppliers, medicines (stock/expiry/cost), and sales
(to derive demand). Run this once before starting the Streamlit app.

    python generate_data.py
"""

import sqlite3
import random
from datetime import date, timedelta

random.seed(42)

DB_PATH = "medical_inventory.db"

# -------------------------------------------------------------------
# Reference data
# -------------------------------------------------------------------
SUPPLIERS = [
    ("MediCorp Pharma", "Delhi", 4.5),
    ("HealWell Distributors", "Mumbai", 4.2),
    ("Sunrise Pharmaceuticals", "Bengaluru", 3.9),
    ("CarePlus Supplies", "Hyderabad", 4.7),
    ("Nova Medico Traders", "Pune", 4.0),
    ("Global Health Supply Co.", "Chennai", 3.8),
]

CATEGORIES = [
    "Analgesics", "Antibiotics", "Antipyretics", "Antacids",
    "Antihistamines", "Cardiac", "Diabetes Care", "Vitamins & Supplements",
    "Respiratory", "Dermatology"
]

MEDICINE_NAMES = [
    ("Paracetamol 500mg", "Antipyretics"),
    ("Ibuprofen 400mg", "Analgesics"),
    ("Amoxicillin 250mg", "Antibiotics"),
    ("Azithromycin 500mg", "Antibiotics"),
    ("Cetirizine 10mg", "Antihistamines"),
    ("Omeprazole 20mg", "Antacids"),
    ("Pantoprazole 40mg", "Antacids"),
    ("Metformin 500mg", "Diabetes Care"),
    ("Insulin Glargine", "Diabetes Care"),
    ("Atorvastatin 10mg", "Cardiac"),
    ("Amlodipine 5mg", "Cardiac"),
    ("Losartan 50mg", "Cardiac"),
    ("Vitamin D3 Sachet", "Vitamins & Supplements"),
    ("Vitamin C 500mg", "Vitamins & Supplements"),
    ("Multivitamin Tablets", "Vitamins & Supplements"),
    ("Salbutamol Inhaler", "Respiratory"),
    ("Montelukast 10mg", "Respiratory"),
    ("Cough Syrup 100ml", "Respiratory"),
    ("Diclofenac Gel", "Dermatology"),
    ("Betamethasone Cream", "Dermatology"),
    ("Aspirin 75mg", "Analgesics"),
    ("Naproxen 250mg", "Analgesics"),
    ("Ceftriaxone Injection", "Antibiotics"),
    ("Doxycycline 100mg", "Antibiotics"),
    ("Loratadine 10mg", "Antihistamines"),
    ("Ranitidine 150mg", "Antacids"),
    ("Glimepiride 2mg", "Diabetes Care"),
    ("Clopidogrel 75mg", "Cardiac"),
    ("Folic Acid Tablets", "Vitamins & Supplements"),
    ("Budesonide Inhaler", "Respiratory"),
]

TODAY = date.today()


def random_date(start_days_ago, end_days_ahead):
    delta_days = random.randint(-start_days_ago, end_days_ahead)
    return TODAY + timedelta(days=delta_days)


def build_database():
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()

    cur.executescript("""
    DROP TABLE IF EXISTS sales;
    DROP TABLE IF EXISTS medicines;
    DROP TABLE IF EXISTS suppliers;

    CREATE TABLE suppliers (
        supplier_id   INTEGER PRIMARY KEY AUTOINCREMENT,
        supplier_name TEXT NOT NULL,
        city          TEXT,
        rating        REAL
    );

    CREATE TABLE medicines (
        medicine_id    INTEGER PRIMARY KEY AUTOINCREMENT,
        medicine_name  TEXT NOT NULL,
        category       TEXT NOT NULL,
        supplier_id    INTEGER NOT NULL,
        batch_no       TEXT,
        cost_price     REAL NOT NULL,
        selling_price  REAL NOT NULL,
        stock_qty      INTEGER NOT NULL,
        reorder_level  INTEGER NOT NULL,
        manufacture_date TEXT,
        expiry_date    TEXT,
        FOREIGN KEY (supplier_id) REFERENCES suppliers(supplier_id)
    );

    CREATE TABLE sales (
        sale_id      INTEGER PRIMARY KEY AUTOINCREMENT,
        medicine_id  INTEGER NOT NULL,
        sale_date    TEXT NOT NULL,
        quantity_sold INTEGER NOT NULL,
        FOREIGN KEY (medicine_id) REFERENCES medicines(medicine_id)
    );
    """)

    # ---------------- Suppliers ----------------
    cur.executemany(
        "INSERT INTO suppliers (supplier_name, city, rating) VALUES (?, ?, ?)",
        SUPPLIERS,
    )

    # ---------------- Medicines ----------------
    medicine_rows = []
    for name, category in MEDICINE_NAMES:
        supplier_id = random.randint(1, len(SUPPLIERS))
        cost_price = round(random.uniform(5, 400), 2)
        selling_price = round(cost_price * random.uniform(1.15, 1.6), 2)
        stock_qty = random.randint(0, 500)
        reorder_level = random.randint(30, 100)
        manufacture_date = random_date(700, -30)  # made 30 days to 700 days ago
        # Mix of expiry situations: some already expired, some expiring soon, most fine
        bucket = random.random()
        if bucket < 0.08:
            expiry_date = random_date(-1, 15)      # already expired recently
        elif bucket < 0.25:
            expiry_date = random_date(-60, 60)     # expiring within ~60 days
        else:
            expiry_date = TODAY + timedelta(days=random.randint(90, 730))  # safe

        batch_no = f"B{random.randint(1000,9999)}"

        medicine_rows.append((
            name, category, supplier_id, batch_no, cost_price, selling_price,
            stock_qty, reorder_level, manufacture_date.isoformat(), expiry_date.isoformat()
        ))

    cur.executemany("""
        INSERT INTO medicines
        (medicine_name, category, supplier_id, batch_no, cost_price, selling_price,
         stock_qty, reorder_level, manufacture_date, expiry_date)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, medicine_rows)

    # ---------------- Sales (demand history, last 12 months) ----------------
    sales_rows = []
    for medicine_id in range(1, len(medicine_rows) + 1):
        # simulate ~12 months of daily-ish demand, aggregated as random transactions
        num_transactions = random.randint(20, 150)
        for _ in range(num_transactions):
            sale_date = TODAY - timedelta(days=random.randint(0, 365))
            qty = random.randint(1, 20)
            sales_rows.append((medicine_id, sale_date.isoformat(), qty))

    cur.executemany(
        "INSERT INTO sales (medicine_id, sale_date, quantity_sold) VALUES (?, ?, ?)",
        sales_rows,
    )

    conn.commit()
    conn.close()
    print(f"Database created: {DB_PATH}")
    print(f"  suppliers: {len(SUPPLIERS)}")
    print(f"  medicines: {len(medicine_rows)}")
    print(f"  sales records: {len(sales_rows)}")


if __name__ == "__main__":
    build_database()

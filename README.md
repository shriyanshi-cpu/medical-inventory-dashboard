# 💊 Medical Inventory Dashboard

A hospital pharmacy analytics dashboard built with **Python + SQLite + Streamlit**.

## Business Questions Answered
1. Which medicines are expiring soon, and how much stock value is at risk?
2. Which medicines are below their reorder level (need urgent restocking)?
3. Which suppliers provide the most stock, at what average cost, and what's their rating?
4. Which medicines are fast-moving vs. slow-moving / dead stock?
5. Which categories hold the most inventory value?
6. What does the monthly sales/demand trend look like?

## Project Structure
```
medical-inventory-dashboard/
├── app.py                 # Streamlit dashboard (main app)
├── generate_data.py        # Creates medical_inventory.db with sample data
├── requirements.txt         # Python dependencies
├── .gitignore
└── README.md
```

## Data Model (SQLite)
- **suppliers** (supplier_id, supplier_name, city, rating)
- **medicines** (medicine_id, medicine_name, category, supplier_id, batch_no,
  cost_price, selling_price, stock_qty, reorder_level, manufacture_date, expiry_date)
- **sales** (sale_id, medicine_id, sale_date, quantity_sold) — used to calculate demand

---

## Part A — Run Locally

### 1. Install Python (if not already)
Check: `python --version` (need 3.9+)

### 2. Install dependencies
```bash
pip install -r requirements.txt
```

### 3. Generate the database
```bash
python generate_data.py
```
This creates `medical_inventory.db` with 6 suppliers, 30 medicines, and
~1000+ sales records spread across the last 12 months.

### 4. Run the dashboard
```bash
streamlit run app.py

```bash
git branch -M main
git remote add origin https://github.com/<your-username>/medical-inventory-dashboard.git
git push -u origin main
```




## Customizing with Real Data
python3 -c "
import sqlite3
import pandas as pd

conn = sqlite3.connect('medical_inventory.db')

pd.read_sql_query('SELECT * FROM suppliers', conn).to_csv('suppliers.csv', index=False)
pd.read_sql_query('SELECT * FROM medicines', conn).to_csv('medicines.csv', index=False)
pd.read_sql_query('SELECT * FROM sales', conn).to_csv('sales.csv', index=False)

conn.close()
print('Done! Created suppliers.csv, medicines.csv, sales.csv')
"


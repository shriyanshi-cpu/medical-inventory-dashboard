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
```
Browser mein khul jayega: `http://localhost:8501`

---

## Part B — Push to GitHub

### 1. GitHub par naya repository banao
- github.com par login karo → top-right **+** → **New repository**
- Name: `medical-inventory-dashboard`
- Public select karo → **Create repository** (README add mat karo, humara already hai)

### 2. Local folder ko Git repo banao
Project folder ke andar terminal/VS Code terminal kholo:
```bash
git init
git add .
git commit -m "Initial commit: Medical Inventory Dashboard"
```

### 3. GitHub se connect karo
GitHub par repo banane ke baad wahan ek URL milega jaisa:
```
https://github.com/<your-username>/medical-inventory-dashboard.git
```
Fir:
```bash
git branch -M main
git remote add origin https://github.com/<your-username>/medical-inventory-dashboard.git
git push -u origin main
```

Agar pehli baar Git use kar rahe ho, GitHub username/password ki jagah ab
**Personal Access Token** maangega (GitHub Settings → Developer Settings →
Personal Access Tokens se bana sakte ho) — password ki jagah wahi token
paste karo.

---

## Part C — Deploy Live (Free) on Streamlit Community Cloud

### 1. Streamlit Cloud account banao
- Jao: https://share.streamlit.io
- **Sign up with GitHub** — apna GitHub account connect karo

### 2. New app deploy karo
- **"Create app"** / **"New app"** button dabao
- Apna GitHub repository select karo: `<your-username>/medical-inventory-dashboard`
- Branch: `main`
- Main file path: `app.py`
- **Deploy** dabao

### 3. Bas ho gaya
2-3 minute mein ek live URL milega jaisa:
```
https://<your-username>-medical-inventory-dashboard.streamlit.app
```
Ye link kisi ke saath bhi share kar sakte ho — koi installation nahi chahiye
unhe, sirf browser mein khul jayega.

### Note on the database on live server
`app.py` khud check karta hai ki `medical_inventory.db` maujood hai ya nahi —
agar nahi hai (jaisa fresh deploy pe ho sakta hai), to khud `generate_data.py`
chala ke database bana leta hai. Isliye alag se kuch karne ki zaroorat nahi.

---

## Customizing with Real Data
Abhi ye synthetic/sample data use kar raha hai. Real pharmacy data ke liye:
1. `generate_data.py` ki jagah apna CSV/Excel data `pandas.read_csv()` se
   load karo aur same schema (suppliers/medicines/sales tables) mein daalo
2. Ya phir MySQL/PostgreSQL jaisa real database use karna ho to `app.py`
   mein `sqlite3.connect(...)` ki jagah `mysql-connector-python` ya
   `psycopg2` use karke connection badal do — baaki dashboard code same rahega

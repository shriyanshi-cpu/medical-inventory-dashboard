"""
app.py — Medical Inventory Dashboard (Hospital Pharmacy)
Run locally:   streamlit run app.py
Deploy free:   Streamlit Community Cloud (see README.md)
"""

import os
import sqlite3
from datetime import date, timedelta

import pandas as pd
import plotly.express as px
import streamlit as st

from generate_data import build_database

DB_PATH = "medical_inventory.db"

# Auto-create the database on first run (handy for fresh deploys where
# the .db file isn't committed or gets wiped between sessions).
if not os.path.exists(DB_PATH):
    build_database()

st.set_page_config(
    page_title="Medical Inventory Dashboard",
    page_icon="💊",
    layout="wide",
)

# -------------------------------------------------------------------
# Data loading
# -------------------------------------------------------------------
@st.cache_data(ttl=300)
def load_data():
    conn = sqlite3.connect(DB_PATH)
    medicines = pd.read_sql_query("SELECT * FROM medicines", conn)
    suppliers = pd.read_sql_query("SELECT * FROM suppliers", conn)
    sales = pd.read_sql_query("SELECT * FROM sales", conn)
    conn.close()

    medicines["expiry_date"] = pd.to_datetime(medicines["expiry_date"])
    medicines["manufacture_date"] = pd.to_datetime(medicines["manufacture_date"])
    sales["sale_date"] = pd.to_datetime(sales["sale_date"])

    medicines["stock_value"] = medicines["stock_qty"] * medicines["cost_price"]
    medicines = medicines.merge(
        suppliers, on="supplier_id", how="left", suffixes=("", "_supplier")
    )
    return medicines, suppliers, sales


medicines, suppliers, sales = load_data()
today = pd.Timestamp(date.today())

# -------------------------------------------------------------------
# Sidebar filters
# -------------------------------------------------------------------
st.sidebar.header("🔍 Filters")

category_filter = st.sidebar.multiselect(
    "Category", options=sorted(medicines["category"].unique()), default=[]
)
supplier_filter = st.sidebar.multiselect(
    "Supplier", options=sorted(medicines["supplier_name"].unique()), default=[]
)

filtered = medicines.copy()
if category_filter:
    filtered = filtered[filtered["category"].isin(category_filter)]
if supplier_filter:
    filtered = filtered[filtered["supplier_name"].isin(supplier_filter)]

st.sidebar.markdown("---")
st.sidebar.caption("Data refreshes every 5 minutes from medical_inventory.db")

# -------------------------------------------------------------------
# Header + KPIs
# -------------------------------------------------------------------
st.title("💊 Medical Inventory Dashboard")
st.caption("Hospital Pharmacy — Stock, Expiry, Supplier & Demand Analytics")

total_medicines = filtered["medicine_id"].nunique()
total_stock_value = filtered["stock_value"].sum()
expiring_30 = filtered[filtered["expiry_date"] <= today + timedelta(days=30)]
low_stock = filtered[filtered["stock_qty"] < filtered["reorder_level"]]

col1, col2, col3, col4 = st.columns(4)
col1.metric("Total Medicines (SKUs)", f"{total_medicines}")
col2.metric("Total Stock Value", f"₹{total_stock_value:,.0f}")
col3.metric("Expiring in 30 Days", f"{expiring_30['medicine_id'].nunique()}",
            delta=f"₹{expiring_30['stock_value'].sum():,.0f} at risk", delta_color="inverse")
col4.metric("Low Stock Alerts", f"{low_stock['medicine_id'].nunique()}")

st.markdown("---")

# -------------------------------------------------------------------
# Tabs for each business question
# -------------------------------------------------------------------
tab1, tab2, tab3, tab4, tab5, tab6 = st.tabs([
    "📅 Expiry Alerts",
    "📦 Low Stock Alerts",
    "🏭 Supplier Analysis",
    "📊 Demand vs Stock",
    "🗂️ Category Overview",
    "📈 Sales Trend",
])

# ---- Tab 1: Expiry Alerts -----------------------------------------
with tab1:
    st.subheader("Medicines Expiring Soon")
    window = st.slider("Show medicines expiring within (days)", 7, 180, 60)
    exp_df = filtered[filtered["expiry_date"] <= today + timedelta(days=window)].copy()
    exp_df["days_to_expiry"] = (exp_df["expiry_date"] - today).dt.days
    exp_df = exp_df.sort_values("days_to_expiry")

    st.dataframe(
        exp_df[["medicine_name", "category", "supplier_name", "batch_no",
                "stock_qty", "expiry_date", "days_to_expiry", "stock_value"]],
        use_container_width=True, hide_index=True
    )

    if not exp_df.empty:
        fig = px.bar(
            exp_df.sort_values("stock_value", ascending=False).head(15),
            x="medicine_name", y="stock_value", color="days_to_expiry",
            color_continuous_scale="RdYlGn",
            title="Financial Value at Risk (Top 15 by stock value)",
            labels={"stock_value": "Stock Value (₹)", "medicine_name": "Medicine"}
        )
        st.plotly_chart(fig, use_container_width=True)
    else:
        st.success("No medicines expiring in this window. ✅")

# ---- Tab 2: Low Stock Alerts ---------------------------------------
with tab2:
    st.subheader("Medicines Below Reorder Level")
    low_df = filtered[filtered["stock_qty"] < filtered["reorder_level"]].copy()
    low_df["shortfall"] = low_df["reorder_level"] - low_df["stock_qty"]
    low_df = low_df.sort_values("shortfall", ascending=False)

    st.dataframe(
        low_df[["medicine_name", "category", "supplier_name", "stock_qty",
                "reorder_level", "shortfall"]],
        use_container_width=True, hide_index=True
    )

    if not low_df.empty:
        fig = px.bar(
            low_df.head(15), x="medicine_name", y=["stock_qty", "reorder_level"],
            barmode="group", title="Current Stock vs Reorder Level (Top 15 shortfalls)"
        )
        st.plotly_chart(fig, use_container_width=True)
    else:
        st.success("No medicines are below reorder level. ✅")

# ---- Tab 3: Supplier Analysis --------------------------------------
with tab3:
    st.subheader("Supplier-wise Performance")
    supplier_summary = filtered.groupby(
        ["supplier_name", "city", "rating"], as_index=False
    ).agg(
        total_stock_value=("stock_value", "sum"),
        num_medicines=("medicine_id", "nunique"),
        avg_cost_price=("cost_price", "mean"),
    ).sort_values("total_stock_value", ascending=False)

    st.dataframe(supplier_summary, use_container_width=True, hide_index=True)

    col_a, col_b = st.columns(2)
    with col_a:
        fig = px.bar(supplier_summary, x="supplier_name", y="total_stock_value",
                     color="rating", title="Stock Value Supplied by Each Supplier",
                     color_continuous_scale="Blues")
        st.plotly_chart(fig, use_container_width=True)
    with col_b:
        fig2 = px.scatter(supplier_summary, x="rating", y="avg_cost_price",
                           size="num_medicines", hover_name="supplier_name",
                           title="Supplier Rating vs Average Cost Price")
        st.plotly_chart(fig2, use_container_width=True)

# ---- Tab 4: Demand vs Stock -----------------------------------------
with tab4:
    st.subheader("Fast Moving vs Slow Moving (Dead Stock) Medicines")

    demand = sales.groupby("medicine_id", as_index=False).agg(
        total_units_sold=("quantity_sold", "sum")
    )
    demand_df = filtered.merge(demand, on="medicine_id", how="left")
    demand_df["total_units_sold"] = demand_df["total_units_sold"].fillna(0)
    demand_df["days_of_stock_left"] = demand_df.apply(
        lambda r: round(r["stock_qty"] / (r["total_units_sold"] / 365), 1)
        if r["total_units_sold"] > 0 else float("inf"),
        axis=1
    )

    fig = px.scatter(
        demand_df, x="total_units_sold", y="stock_qty",
        color="category", size="stock_value", hover_name="medicine_name",
        title="Demand (units sold/year) vs Current Stock — bottom-right = dead stock risk"
    )
    st.plotly_chart(fig, use_container_width=True)

    st.markdown("**⚠️ Dead / Slow-moving stock** (low sales, high stock on hand):")
    dead_stock = demand_df[
        (demand_df["total_units_sold"] < demand_df["total_units_sold"].median()) &
        (demand_df["stock_qty"] > demand_df["stock_qty"].median())
    ].sort_values("stock_value", ascending=False)
    st.dataframe(
        dead_stock[["medicine_name", "category", "stock_qty", "total_units_sold", "stock_value"]],
        use_container_width=True, hide_index=True
    )

# ---- Tab 5: Category Overview ---------------------------------------
with tab5:
    st.subheader("Inventory Value by Category")
    cat_summary = filtered.groupby("category", as_index=False).agg(
        total_stock_value=("stock_value", "sum"),
        num_medicines=("medicine_id", "nunique"),
    ).sort_values("total_stock_value", ascending=False)

    col_a, col_b = st.columns([2, 1])
    with col_a:
        fig = px.bar(cat_summary, x="category", y="total_stock_value",
                     title="Stock Value by Category")
        st.plotly_chart(fig, use_container_width=True)
    with col_b:
        fig2 = px.pie(cat_summary, names="category", values="total_stock_value",
                      title="Category Share of Total Value")
        st.plotly_chart(fig2, use_container_width=True)

    st.dataframe(cat_summary, use_container_width=True, hide_index=True)

# ---- Tab 6: Sales Trend -----------------------------------------------
with tab6:
    st.subheader("Monthly Sales Trend (Units Sold)")
    sales_with_cat = sales.merge(
        medicines[["medicine_id", "category", "medicine_name"]], on="medicine_id"
    )
    if category_filter:
        sales_with_cat = sales_with_cat[sales_with_cat["category"].isin(category_filter)]

    sales_with_cat["month"] = sales_with_cat["sale_date"].dt.to_period("M").astype(str)
    monthly = sales_with_cat.groupby("month", as_index=False)["quantity_sold"].sum()

    fig = px.line(monthly, x="month", y="quantity_sold", markers=True,
                  title="Units Sold per Month")
    st.plotly_chart(fig, use_container_width=True)

    st.subheader("Full Inventory Table")
    st.dataframe(
        filtered[["medicine_name", "category", "supplier_name", "batch_no",
                  "cost_price", "selling_price", "stock_qty", "reorder_level",
                  "expiry_date", "stock_value"]],
        use_container_width=True, hide_index=True
    )

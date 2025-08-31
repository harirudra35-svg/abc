# resell_tracker_streamlit_updated.py

import streamlit as st
import pandas as pd
import os
from datetime import datetime

# CSV database
APP_DB = "resell_tracker_streamlit.csv"

# Create CSV if not exists
if not os.path.exists(APP_DB):
    df = pd.DataFrame(columns=[
        "Date","Item","Source","Purchase Price","Selling Price",
        "Marketplace Fees","Shipping Fees","Other Expenses","Profit","Sold"
    ])
    df.to_csv(APP_DB, index=False)

# Load data
def load_data():
    return pd.read_csv(APP_DB)

def save_data(df):
    df.to_csv(APP_DB, index=False)

df = load_data()

st.set_page_config(page_title="Resell Tracker", layout="wide")
st.title("Resell Tracker")

# Sidebar navigation
tab = st.sidebar.radio("Go to", ["Manage Items", "Analytics"])

# --- Manage Items Tab ---
if tab == "Manage Items":
    st.header("Add / Manage Items")

    with st.form("add_item_form"):
        col1, col2 = st.columns(2)
        with col1:
            date = st.date_input("Date", datetime.today())
            item_name = st.text_input("Item Name")
            source = st.selectbox("Source", ["Temu","Marketplace","Amazon","eBay","Other"])
            purchase_price = st.text_input("Purchase Price ($)")
        with col2:
            selling_price = st.text_input("Selling Price ($)", value="")
            marketplace_fees = st.text_input("Marketplace Fees ($)", value="")
            shipping_fees = st.text_input("Shipping Fees ($)", value="")
            other_expenses = st.text_input("Other Expenses ($)", value="")

        submitted = st.form_submit_button("Add Item")
        if submitted:
            try:
                purchase = float(purchase_price) if purchase_price else 0
                selling = float(selling_price) if selling_price else 0
                marketplace = float(marketplace_fees) if marketplace_fees else 0
                shipping = float(shipping_fees) if shipping_fees else 0
                other = float(other_expenses) if other_expenses else 0
            except:
                st.error("Please enter valid numbers!")
                st.stop()

            profit = 0 if selling == 0 else selling - (purchase + marketplace + shipping + other)
            new_row = {
                "Date": date.strftime("%Y-%m-%d"),
                "Item": item_name,
                "Source": source,
                "Purchase Price": purchase,
                "Selling Price": selling,
                "Marketplace Fees": marketplace,
                "Shipping Fees": shipping,
                "Other Expenses": other,
                "Profit": profit,
                "Sold": "Yes" if selling>0 else "No"
            }

            # Use pd.concat instead of append
            df = pd.concat([df, pd.DataFrame([new_row])], ignore_index=True)
            save_data(df)
            st.success(f"Item '{item_name}' added!")

    st.subheader("All Items")
    df_display = df.copy()
    df_display["Purchase Price"] = df_display["Purchase Price"].apply(lambda x: f"${x}")
    df_display["Selling Price"] = df_display["Selling Price"].apply(lambda x: f"${x}" if x>0 else "")
    st.dataframe(df_display, use_container_width=True)

    st.subheader("Mark Item as Sold")
    unsold_items = df[df["Sold"]=="No"]["Item"].tolist()
    if unsold_items:
        selected_item = st.selectbox("Select Item to Mark as Sold", unsold_items)
        selling_input = st.text_input(f"Selling Price for '{selected_item}'")
        if st.button("Mark as Sold"):
            if not selling_input:
                st.error("Enter selling price first!")
            else:
                try:
                    selling_val = float(selling_input)
                except:
                    st.error("Enter a valid number for selling price!")
                    st.stop()
                idx = df[df["Item"]==selected_item].index[0]
                purchase = df.at[idx,"Purchase Price"]
                marketplace = df.at[idx,"Marketplace Fees"]
                shipping = df.at[idx,"Shipping Fees"]
                other = df.at[idx,"Other Expenses"]
                profit = selling_val - (purchase + marketplace + shipping + other)
                df.at[idx,"Selling Price"] = selling_val
                df.at[idx,"Profit"] = profit
                df.at[idx,"Sold"] = "Yes"
                save_data(df)
                st.success(f"Item '{selected_item}' marked as sold! Profit: ${profit:.2f}")
                st.experimental_rerun()
    else:
        st.info("No unsold items available.")

# --- Analytics Tab ---
elif tab == "Analytics":
    st.header("Analytics")
    now = datetime.now()
    month_str = now.strftime("%Y-%m")
    df_month = df[(df["Sold"]=="Yes") & (df["Date"].astype(str).str.startswith(month_str))]

    total_profit = df_month["Profit"].sum()
    st.metric("Total Profit This Month", f"${total_profit:.2f}")

    if not df_month.empty:
        highest_selling = df_month.loc[df_month["Selling Price"].idxmax()]
        st.metric(
            "Highest Selling Product This Month",
            f"{highest_selling['Item']} (${highest_selling['Selling Price']})"
        )
    else:
        st.info("No items sold this month yet.")

    st.subheader("All Sold Items This Month")
    df_month_display = df_month.copy()
    df_month_display["Purchase Price"] = df_month_display["Purchase Price"].apply(lambda x: f"${x}")
    df_month_display["Selling Price"] = df_month_display["Selling Price"].apply(lambda x: f"${x}")
    df_month_display["Profit"] = df_month_display["Profit"].apply(lambda x: f"${x}")
    st.dataframe(df_month_display, use_container_width=True)

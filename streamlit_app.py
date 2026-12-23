
import streamlit as st
import pandas as pd
import plotly.express as px
from database import get_connection, create_table
from datetime import date

# Page configuration
st.set_page_config(
    page_title="Python Expense Tracker",
    page_icon="💰",
    layout="wide"
)

# Create database table
create_table()

# Application title
st.title("💰 Python Expense Tracker")
st.caption("Manage your income, expenses and monthly financial activities.")

# Fetch transactions
def get_transactions():
    conn = get_connection()
    data = conn.execute(
        "SELECT * FROM expenses ORDER BY date DESC"
    ).fetchall()
    conn.close()

    return [dict(row) for row in data]


# Dashboard calculations
transactions = get_transactions()

df = pd.DataFrame(transactions)

if not df.empty:
    income = df[df["transaction_type"] == "Income"]["amount"].sum()
    expenses = df[df["transaction_type"] == "Expense"]["amount"].sum()
else:
    income = 0
    expenses = 0

balance = income - expenses

# Dashboard metrics
st.subheader("📊 Financial Dashboard")

col1, col2, col3 = st.columns(3)

col1.metric("Total Income", f"₹{income:,.2f}")
col2.metric("Total Expenses", f"₹{expenses:,.2f}")
col3.metric("Available Balance", f"₹{balance:,.2f}")

st.divider()

# Add transaction
st.subheader("➕ Add New Transaction")

with st.form("add_transaction_form", clear_on_submit=True):

    title = st.text_input("Transaction Title")

    col1, col2 = st.columns(2)

    with col1:
        amount = st.number_input(
            "Amount (₹)",
            min_value=0.0,
            step=100.0
        )

        category = st.selectbox(
            "Category",
            ["Food", "Travel", "Shopping", "Education",
             "Bills", "Salary", "Other"]
        )

    with col2:
        transaction_type = st.selectbox(
            "Transaction Type",
            ["Expense", "Income"]
        )

        transaction_date = st.date_input(
            "Date",
            value=date.today()
        )

    description = st.text_area("Description")

    submitted = st.form_submit_button(
        "Add Transaction",
        use_container_width=True
    )

    if submitted:
        if not title.strip() or amount <= 0:
            st.error("Please enter a valid title and amount.")
        else:
            conn = get_connection()

            conn.execute("""
                INSERT INTO expenses
                (title, amount, category, date, description, transaction_type)
                VALUES (?, ?, ?, ?, ?, ?)
            """, (
                title.strip(),
                amount,
                category,
                transaction_date.isoformat(),
                description.strip(),
                transaction_type
            ))

            conn.commit()
            conn.close()

            st.success("Transaction added successfully!")
            st.rerun()

st.divider()

# Transaction history
st.subheader("📋 Recent Transactions")

transactions = get_transactions()
df = pd.DataFrame(transactions)

if not df.empty:

    display_df = df[
        ["id", "title", "amount", "category",
         "date", "transaction_type", "description"]
    ].copy()

    st.dataframe(
        display_df,
        use_container_width=True,
        hide_index=True
    )

    st.divider()

    # Edit and delete
    st.subheader("✏️ Manage Transactions")

    transaction_options = {
        row["id"]: f'{row["title"]} - ₹{row["amount"]:,.2f} (ID: {row["id"]})'
        for row in transactions
    }

    selected_id = st.selectbox(
        "Select a transaction",
        options=list(transaction_options.keys()),
        format_func=lambda x: transaction_options[x]
    )

    selected_transaction = next(
        row for row in transactions
        if row["id"] == selected_id
    )

    with st.expander("Edit Selected Transaction"):

        with st.form("edit_transaction_form"):

            edit_title = st.text_input(
                "Title",
                value=selected_transaction["title"]
            )

            edit_amount = st.number_input(
                "Amount (₹)",
                min_value=0.01,
                value=float(selected_transaction["amount"]),
                step=100.0
            )

            edit_category = st.selectbox(
                "Category",
                ["Food", "Travel", "Shopping", "Education",
                 "Bills", "Salary", "Other"],
                index=(
                    ["Food", "Travel", "Shopping", "Education",
                     "Bills", "Salary", "Other"].index(
                        selected_transaction["category"]
                    )
                    if selected_transaction["category"] in
                    ["Food", "Travel", "Shopping", "Education",
                     "Bills", "Salary", "Other"] else 6
                )
            )

            edit_date = st.date_input(
                "Date",
                value=date.fromisoformat(selected_transaction["date"])
            )

            edit_description = st.text_area(
                "Description",
                value=selected_transaction["description"] or ""
            )

            edit_type = st.selectbox(
                "Transaction Type",
                ["Expense", "Income"],
                index=(
                    0 if selected_transaction["transaction_type"] == "Expense"
                    else 1
                )
            )

            update = st.form_submit_button("Update Transaction")

            if update:
                if not edit_title.strip() or edit_amount <= 0:
                    st.error("Enter valid transaction details.")
                else:
                    conn = get_connection()

                    conn.execute("""
                        UPDATE expenses
                        SET title = ?, amount = ?, category = ?,
                            date = ?, description = ?, transaction_type = ?
                        WHERE id = ?
                    """, (
                        edit_title.strip(),
                        edit_amount,
                        edit_category,
                        edit_date.isoformat(),
                        edit_description.strip(),
                        edit_type,
                        selected_id
                    ))

                    conn.commit()
                    conn.close()

                    st.success("Transaction updated successfully!")
                    st.rerun()

    if st.button("🗑️ Delete Selected Transaction"):
        conn = get_connection()
        conn.execute(
            "DELETE FROM expenses WHERE id = ?",
            (selected_id,)
        )
        conn.commit()
        conn.close()

        st.success("Transaction deleted successfully!")
        st.rerun()

    st.divider()

    # Monthly analytics
    st.subheader("📈 Monthly Expense Analytics")

    df["date"] = pd.to_datetime(df["date"])
    df["month"] = df["date"].dt.strftime("%Y-%m")

    monthly_data = (
        df[df["transaction_type"] == "Expense"]
        .groupby("month")["amount"]
        .sum()
        .reset_index()
    )

    if not monthly_data.empty:
        fig = px.bar(
            monthly_data,
            x="month",
            y="amount",
            title="Monthly Expenses",
            labels={
                "month": "Month",
                "amount": "Expenses (₹)"
            },
            text_auto=".2f"
        )

        st.plotly_chart(fig, use_container_width=True)
    else:
        st.info("No expense data available for analytics.")

else:
    st.info("No transactions yet. Add your first transaction above!")

st.divider()

st.caption("Python Expense Tracker | Built with Python, Streamlit and SQLite")

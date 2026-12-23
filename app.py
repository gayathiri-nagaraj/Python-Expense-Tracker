
import os
import logging

from flask import Flask, render_template, request, redirect, url_for
from database import get_connection, create_table
from models.analytics import get_monthly_expenses, create_expense_chart

app = Flask(__name__)

# Create logs folder automatically
os.makedirs("logs", exist_ok=True)

# Configure logging
logging.basicConfig(
    filename="logs/app.log",
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)

# Create database table
create_table()


@app.route("/")
def home():
    conn = get_connection()

    expenses = conn.execute(
        "SELECT * FROM expenses ORDER BY date DESC"
    ).fetchall()

    income = conn.execute("""
        SELECT COALESCE(SUM(amount), 0)
        FROM expenses
        WHERE transaction_type = 'Income'
    """).fetchone()[0]

    total_expenses = conn.execute("""
        SELECT COALESCE(SUM(amount), 0)
        FROM expenses
        WHERE transaction_type = 'Expense'
    """).fetchone()[0]

    balance = income - total_expenses

    records = conn.execute("""
        SELECT date, amount, transaction_type
        FROM expenses
    """).fetchall()

    conn.close()

    monthly_data = get_monthly_expenses(
        [dict(row) for row in records]
    )

    chart_html = create_expense_chart(monthly_data)

    return render_template(
        "index.html",
        expenses=expenses,
        income=income,
        total=total_expenses,
        balance=balance,
        chart_html=chart_html
    )


@app.route("/add", methods=["POST"])
def add_expense():
    try:
        title = request.form["title"].strip()
        amount = float(request.form["amount"])
        category = request.form["category"]
        date = request.form["date"]
        description = request.form.get("description", "").strip()
        transaction_type = request.form["transaction_type"]

        if not title or amount <= 0:
            raise ValueError("Invalid transaction details")

        if transaction_type not in ["Income", "Expense"]:
            raise ValueError("Invalid transaction type")

        conn = get_connection()

        conn.execute("""
            INSERT INTO expenses
            (title, amount, category, date, description, transaction_type)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (
            title, amount, category, date,
            description, transaction_type
        ))

        conn.commit()
        conn.close()

        logging.info(
            "%s added: %s",
            transaction_type,
            title
        )

    except (ValueError, KeyError) as error:
        logging.error("Transaction validation failed: %s", error)

    return redirect(url_for("home"))


@app.route("/delete/<int:expense_id>")
def delete_expense(expense_id):
    conn = get_connection()

    conn.execute(
        "DELETE FROM expenses WHERE id = ?",
        (expense_id,)
    )

    conn.commit()
    conn.close()

    logging.info("Expense deleted: ID %s", expense_id)

    return redirect(url_for("home"))


@app.route("/edit/<int:expense_id>", methods=["GET", "POST"])
def edit_expense(expense_id):
    conn = get_connection()

    expense = conn.execute(
        "SELECT * FROM expenses WHERE id = ?",
        (expense_id,)
    ).fetchone()

    if expense is None:
        conn.close()
        return "Expense not found", 404

    if request.method == "POST":
        try:
            title = request.form["title"].strip()
            amount = float(request.form["amount"])
            category = request.form["category"]
            date = request.form["date"]
            description = request.form.get("description", "").strip()

            if not title or amount <= 0:
                raise ValueError("Invalid expense details")

            conn.execute("""
                UPDATE expenses
                SET title = ?, amount = ?, category = ?,
                    date = ?, description = ?
                WHERE id = ?
            """, (
                title, amount, category,
                date, description, expense_id
            ))

            conn.commit()

            logging.info("Expense updated: ID %s", expense_id)

            conn.close()
            return redirect(url_for("home"))

        except (ValueError, KeyError) as error:
            logging.error("Expense update failed: %s", error)

    conn.close()

    return render_template("edit.html", expense=expense)


if __name__ == "__main__":
    try:
        logging.info("Expense Tracker application started")
        app.run(debug=False)

    except Exception as error:
        logging.exception("Application failed: %s", error)


import pandas as pd
import plotly.express as px


def get_monthly_expenses(records):

    if not records:
        return pd.DataFrame(
            columns=["month", "amount"]
        )

    df = pd.DataFrame(records)

    df["date"] = pd.to_datetime(df["date"])

    df["month"] = df["date"].dt.strftime("%Y-%m")

    monthly_data = (
        df[df["transaction_type"] == "Expense"]
        .groupby("month")["amount"]
        .sum()
        .reset_index()
    )

    return monthly_data


def create_expense_chart(data):

    if data.empty:
        return None

    fig = px.bar(
        data,
        x="month",
        y="amount",
        title="Monthly Expense Analysis",
        labels={
            "month": "Month",
            "amount": "Expenses (₹)"
        }
    )

    fig.update_layout(
        template="plotly_dark",
        paper_bgcolor="#141f33",
        plot_bgcolor="#141f33",
        font_color="white"
    )

    return fig.to_html(
        full_html=False,
        include_plotlyjs="cdn"
    )

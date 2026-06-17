import sqlite3
import pandas as pd
import numpy as np


def load_data(db_path):
    """
    Load orders and customers tables from SQLite database.
    Only completed orders are included.
    """
    try:
        conn = sqlite3.connect(db_path)

        orders = pd.read_sql_query(
            "SELECT * FROM orders WHERE status = 'completed'", conn
        )

        customers = pd.read_sql_query(
            "SELECT * FROM customers", conn
        )

        conn.close()

        return orders, customers

    except Exception as e:
        raise RuntimeError(f"Database loading failed: {e}")


def compute_monthly_city_sales(orders, customers):
    """
    Compute monthly sales analytics per city.
    """

    # Merge orders with customer information
    df = orders.merge(customers, on="customer_id", how="inner")

    # Convert date column
    df["order_date"] = pd.to_datetime(df["order_date"])

    # Extract month
    df["month"] = df["order_date"].dt.strftime("%Y-%m")

    # Aggregate metrics
    monthly = df.groupby(["month", "city"]).agg(
        total_revenue=("total_amount", "sum"),
        total_orders=("order_id", "count"),
        active_customers=("customer_id", "nunique"),
        avg_order_value=("total_amount", "mean"),
    ).reset_index()

    # Rank cities within each month
    monthly["city_rank_in_month"] = (
        monthly.groupby("month")["total_revenue"]
        .rank(method="min", ascending=False)
        .astype(int)
    )

    # Previous month revenue per city
    monthly = monthly.sort_values(["city", "month"])

    monthly["previous_month_revenue"] = (
        monthly.groupby("city")["total_revenue"].shift(1)
    )

    # Revenue growth
    monthly["revenue_growth"] = (
        monthly["total_revenue"] - monthly["previous_month_revenue"]
    )

    monthly["revenue_growth_percent"] = np.where(
        (monthly["previous_month_revenue"].isna()) |
        (monthly["previous_month_revenue"] == 0),
        None,
        (
            (monthly["total_revenue"] -
             monthly["previous_month_revenue"])
            * 100
            / monthly["previous_month_revenue"]
        ).round(2),
    )

    # Revenue category
    conditions = [
        monthly["total_revenue"] >= 3000,
        monthly["total_revenue"] >= 1000
    ]

    choices = [
        "High Revenue",
        "Medium Revenue"
    ]

    monthly["city_category"] = np.select(
        conditions,
        choices,
        default="Low Revenue"
    )

    # Round values
    monthly["avg_order_value"] = monthly["avg_order_value"].round(2)

    result = monthly[[
        "month",
        "city",
        "total_revenue",
        "total_orders",
        "active_customers",
        "avg_order_value",
        "city_rank_in_month",
        "previous_month_revenue",
        "revenue_growth",
        "revenue_growth_percent",
        "city_category"
    ]].sort_values(["month", "city_rank_in_month"])

    return result


def main():
    """
    Main execution function
    """

    db_path = "database.db"

    orders, customers = load_data(db_path)

    result = compute_monthly_city_sales(
        orders,
        customers
    )

    print(result)

    # Optional: save result
    result.to_csv("monthly_city_sales.csv", index=False)


if __name__ == "__main__":
    main()

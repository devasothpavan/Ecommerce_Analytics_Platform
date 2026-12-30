
from database.db_connection import get_connection


def time_analysis():

    conn = get_connection()
    cursor = conn.cursor()

    try:

        # DAILY SALES ANALYSIS

        daily_query = """
        SELECT
            CAST(o.order_date AS DATE) AS Sales_Date,
            SUM(
                (oi.quantity * oi.unit_price) - oi.discount
            ) AS Total_Revenue
        FROM dbo.orders o
        INNER JOIN dbo.order_items oi
            ON o.order_id = oi.order_id
        GROUP BY CAST(o.order_date AS DATE)
        ORDER BY Sales_Date;
        """

        cursor.execute(daily_query)
        daily_results = cursor.fetchall()

        print("=" * 60)
        print("             DAILY SALES ANALYSIS")
        print("=" * 60)

        for row in daily_results:
            print(f"Date: {row[0]}")
            print(f"Revenue: ₹{row[1]:,.2f}")
            print("-" * 60)


        # WEEKLY SALES ANALYSIS

        weekly_query = """
        SELECT
            YEAR(o.order_date) AS Sales_Year,
            DATEPART(ISO_WEEK, o.order_date) AS Sales_Week,
            SUM(
                (oi.quantity * oi.unit_price) - oi.discount
            ) AS Total_Revenue
        FROM dbo.orders o
        INNER JOIN dbo.order_items oi
            ON o.order_id = oi.order_id
        GROUP BY
            YEAR(o.order_date),
            DATEPART(ISO_WEEK, o.order_date)
        ORDER BY
            Sales_Year,
            Sales_Week;
        """

        cursor.execute(weekly_query)
        weekly_results = cursor.fetchall()

        print("\n")
        print("=" * 60)
        print("             WEEKLY SALES ANALYSIS")
        print("=" * 60)

        for row in weekly_results:
            print(f"Year: {row[0]}")
            print(f"Week: {row[1]}")
            print(f"Revenue: ₹{row[2]:,.2f}")
            print("-" * 60)


        # MONTHLY SALES ANALYSIS

        monthly_query = """
        SELECT
            YEAR(o.order_date) AS Sales_Year,
            MONTH(o.order_date) AS Sales_Month,
            SUM(
                (oi.quantity * oi.unit_price) - oi.discount
            ) AS Total_Revenue
        FROM dbo.orders o
        INNER JOIN dbo.order_items oi
            ON o.order_id = oi.order_id
        GROUP BY
            YEAR(o.order_date),
            MONTH(o.order_date)
        ORDER BY
            Sales_Year,
            Sales_Month;
        """

        cursor.execute(monthly_query)
        monthly_results = cursor.fetchall()

        print("\n")
        print("=" * 60)
        print("             MONTHLY SALES ANALYSIS")
        print("=" * 60)

        for row in monthly_results:
            print(f"Year: {row[0]}")
            print(f"Month: {row[1]}")
            print(f"Revenue: ₹{row[2]:,.2f}")
            print("-" * 60)

    finally:
        cursor.close()
        conn.close()


if __name__ == "__main__":
    time_analysis()

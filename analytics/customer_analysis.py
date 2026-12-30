
from database.db_connection import get_connection


def customer_analysis():

    conn = get_connection()
    cursor = conn.cursor()

    try:
        query = """
        SELECT
            c.customer_id,
            c.customer_name,
            COUNT(DISTINCT o.order_id) AS Total_Orders,
            SUM((oi.quantity * oi.unit_price) - oi.discount) AS Total_Spent,
            SUM((oi.quantity * oi.unit_price) - oi.discount)
                / NULLIF(COUNT(DISTINCT o.order_id), 0) AS Average_Order_Value
        FROM dbo.customers c
        INNER JOIN dbo.orders o
            ON c.customer_id = o.customer_id
        INNER JOIN dbo.order_items oi
            ON o.order_id = oi.order_id
        GROUP BY
            c.customer_id,
            c.customer_name
        ORDER BY Total_Spent DESC;
        """

        cursor.execute(query)
        results = cursor.fetchall()

        print("=" * 65)
        print("             CUSTOMER PURCHASING ANALYSIS")
        print("=" * 65)

        for row in results:
            print(f"Customer ID: {row[0]}")
            print(f"Customer Name: {row[1]}")
            print(f"Total Orders: {row[2]}")
            print(f"Total Spent: ₹{row[3]:,.2f}")
            print(f"Average Order Value: ₹{row[4]:,.2f}")
            print("-" * 65)

    finally:
        cursor.close()
        conn.close()


if __name__ == "__main__":
    customer_analysis()

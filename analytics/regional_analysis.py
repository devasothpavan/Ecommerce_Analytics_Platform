
from database.db_connection import get_connection


def regional_analysis():

    conn = get_connection()
    cursor = conn.cursor()

    try:
        query = """
        SELECT
            o.shipping_region,
            COUNT(DISTINCT o.order_id) AS Total_Orders,
            SUM(oi.quantity) AS Total_Quantity_Sold,
            SUM(
                (oi.quantity * oi.unit_price) - oi.discount
            ) AS Total_Revenue
        FROM dbo.orders o
        INNER JOIN dbo.order_items oi
            ON o.order_id = oi.order_id
        GROUP BY o.shipping_region
        ORDER BY Total_Revenue DESC;
        """

        cursor.execute(query)
        results = cursor.fetchall()

        print("=" * 65)
        print("             REGIONAL SALES ANALYSIS")
        print("=" * 65)

        for row in results:
            print(f"Region: {row[0]}")
            print(f"Total Orders: {row[1]}")
            print(f"Quantity Sold: {row[2]}")
            print(f"Total Revenue: ₹{row[3]:,.2f}")
            print("-" * 65)

    finally:
        cursor.close()
        conn.close()


if __name__ == "__main__":
    regional_analysis()

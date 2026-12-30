
from database.db_connection import get_connection


def category_analysis():

    conn = get_connection()
    cursor = conn.cursor()

    try:
        query = """
        SELECT
            p.category,
            SUM(oi.quantity) AS Total_Quantity_Sold,
            SUM((oi.quantity * oi.unit_price) - oi.discount) AS Total_Revenue,
            SUM(oi.quantity * p.cost_price) AS Total_Cost,
            SUM((oi.quantity * oi.unit_price) - oi.discount)
                - SUM(oi.quantity * p.cost_price) AS Total_Profit
        FROM dbo.products p
        INNER JOIN dbo.order_items oi
            ON p.product_id = oi.product_id
        GROUP BY p.category
        ORDER BY Total_Revenue DESC;
        """

        cursor.execute(query)
        results = cursor.fetchall()

        print("=" * 65)
        print("             CATEGORY-WISE ANALYSIS")
        print("=" * 65)

        for row in results:
            print(f"Category: {row[0]}")
            print(f"Quantity Sold: {row[1]}")
            print(f"Revenue: ₹{row[2]:,.2f}")
            print(f"Cost: ₹{row[3]:,.2f}")
            print(f"Gross Profit: ₹{row[4]:,.2f}")
            print("-" * 65)

    finally:
        cursor.close()
        conn.close()


if __name__ == "__main__":
    category_analysis()

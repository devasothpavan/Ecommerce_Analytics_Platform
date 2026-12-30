
from database.db_connection import get_connection


def order_status_analysis():

    conn = get_connection()
    cursor = conn.cursor()

    try:
        query = """
        SELECT
            order_status,
            COUNT(*) AS Total_Orders
        FROM dbo.orders
        GROUP BY order_status
        ORDER BY Total_Orders DESC;
        """

        cursor.execute(query)
        results = cursor.fetchall()

        print("=" * 55)
        print("             ORDER STATUS ANALYSIS")
        print("=" * 55)

        for row in results:
            print(f"Order Status: {row[0]}")
            print(f"Total Orders: {row[1]}")
            print("-" * 55)

    finally:
        cursor.close()
        conn.close()


if __name__ == "__main__":
    order_status_analysis()

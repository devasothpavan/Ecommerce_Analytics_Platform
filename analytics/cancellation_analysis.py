
from database.db_connection import get_connection


def cancellation_analysis():

    conn = get_connection()
    cursor = conn.cursor()

    try:
        query = """
        SELECT
            COUNT(*) AS Total_Orders,
            SUM(
                CASE
                    WHEN order_status = 'Cancelled' THEN 1
                    ELSE 0
                END
            ) AS Cancelled_Orders
        FROM dbo.orders;
        """

        cursor.execute(query)
        result = cursor.fetchone()

        total_orders = result[0] or 0
        cancelled_orders = result[1] or 0

        cancellation_rate = (
            cancelled_orders / total_orders * 100
            if total_orders > 0 else 0
        )

        print("=" * 55)
        print("             ORDER CANCELLATION ANALYSIS")
        print("=" * 55)

        print(f"Total Orders: {total_orders}")
        print(f"Cancelled Orders: {cancelled_orders}")
        print(f"Cancellation Rate: {cancellation_rate:.2f}%")

        print("=" * 55)

    finally:
        cursor.close()
        conn.close()


if __name__ == "__main__":
    cancellation_analysis()

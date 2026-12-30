
from database.db_connection import get_connection


def calculate_total_revenue():

    conn = get_connection()
    cursor = conn.cursor()

    try:
        query = """
        SELECT
            SUM(amount) AS Total_Revenue
        FROM dbo.payments
        WHERE payment_status = 'Completed'
        """

        cursor.execute(query)

        result = cursor.fetchone()

        total_revenue = result[0] if result[0] is not None else 0

        print("=" * 40)
        print("          REVENUE ANALYSIS")
        print("=" * 40)

        print(f"Total Completed Payment Amount: ₹{total_revenue:,.2f}")

        print("=" * 40)

    finally:
        cursor.close()
        conn.close()


if __name__ == "__main__":
    calculate_total_revenue()

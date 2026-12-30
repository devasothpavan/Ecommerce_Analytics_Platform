
from database.db_connection import get_connection


def payment_analysis():

    conn = get_connection()
    cursor = conn.cursor()

    try:
        query = """
        SELECT
            payment_method,
            payment_status,
            COUNT(*) AS Total_Transactions,
            SUM(amount) AS Total_Amount
        FROM dbo.payments
        GROUP BY
            payment_method,
            payment_status
        ORDER BY
            payment_method,
            payment_status;
        """

        cursor.execute(query)
        results = cursor.fetchall()

        print("=" * 65)
        print("             PAYMENT ANALYSIS")
        print("=" * 65)

        for row in results:
            print(f"Payment Method: {row[0]}")
            print(f"Payment Status: {row[1]}")
            print(f"Transactions: {row[2]}")
            print(f"Total Amount: ₹{row[3]:,.2f}")
            print("-" * 65)

    finally:
        cursor.close()
        conn.close()


if __name__ == "__main__":
    payment_analysis()

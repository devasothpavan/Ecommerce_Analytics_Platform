
from database.db_connection import get_connection


def return_analysis():

    conn = get_connection()
    cursor = conn.cursor()

    try:
        query = """
        SELECT
            return_reason,
            return_status,
            COUNT(*) AS Total_Returns,
            SUM(return_quantity) AS Total_Returned_Quantity,
            SUM(refund_amount) AS Total_Refund
        FROM dbo.returns
        GROUP BY
            return_reason,
            return_status
        ORDER BY Total_Returns DESC;
        """

        cursor.execute(query)
        results = cursor.fetchall()

        print("=" * 65)
        print("             RETURNS AND REFUND ANALYSIS")
        print("=" * 65)

        for row in results:
            print(f"Return Reason: {row[0]}")
            print(f"Return Status: {row[1]}")
            print(f"Total Returns: {row[2]}")
            print(f"Returned Quantity: {row[3]}")
            print(f"Refund Amount: ₹{row[4]:,.2f}")
            print("-" * 65)

    finally:
        cursor.close()
        conn.close()


if __name__ == "__main__":
    return_analysis()

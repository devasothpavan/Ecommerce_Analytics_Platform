from database.db_connection import get_connection


def calculate_profit():

    conn = get_connection()
    cursor = conn.cursor()

    try:
        query = """
        SELECT
            SUM(
                (oi.quantity * oi.unit_price) - oi.discount
            ) AS Total_Revenue,

            SUM(
                oi.quantity * p.cost_price
            ) AS Total_Cost

        FROM dbo.order_items oi
        INNER JOIN dbo.products p
            ON oi.product_id = p.product_id;
        """

        cursor.execute(query)
        result = cursor.fetchone()

        revenue = result[0] or 0
        cost = result[1] or 0
        profit = revenue - cost

        print("=" * 40)
        print("          PROFIT ANALYSIS")
        print("=" * 40)

        print(f"Total Revenue: ₹{revenue:,.2f}")
        print(f"Total Cost:    ₹{cost:,.2f}")
        print(f"Gross Profit:  ₹{profit:,.2f}")

        print("=" * 40)

    finally:
        cursor.close()
        conn.close()


if __name__ == "__main__":
    calculate_profit()
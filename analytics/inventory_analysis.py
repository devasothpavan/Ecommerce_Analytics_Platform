
from database.db_connection import get_connection


def inventory_analysis():

    conn = get_connection()
    cursor = conn.cursor()

    try:

        query = """
        SELECT
            p.product_id,
            p.product_name,
            p.stock_quantity AS Current_Recorded_Stock,

            COALESCE(
                SUM(
                    CASE
                        WHEN i.transaction_type = 'Sale'
                        THEN ABS(i.quantity_changed)
                        ELSE 0
                    END
                ), 0
            ) AS Total_Stock_Sold,

            COALESCE(
                SUM(
                    CASE
                        WHEN i.transaction_type = 'Return'
                        THEN ABS(i.quantity_changed)
                        ELSE 0
                    END
                ), 0
            ) AS Total_Stock_Returned,

            COALESCE(
                SUM(
                    CASE
                        WHEN i.transaction_type = 'Sale'
                        THEN ABS(i.quantity_changed)
                        WHEN i.transaction_type = 'Return'
                        THEN -ABS(i.quantity_changed)
                        ELSE 0
                    END
                ), 0
            ) AS Net_Stock_Reduction

        FROM dbo.products p

        LEFT JOIN dbo.inventory i
            ON p.product_id = i.product_id

        GROUP BY
            p.product_id,
            p.product_name,
            p.stock_quantity

        ORDER BY p.product_id;
        """

        cursor.execute(query)
        results = cursor.fetchall()

        print("=" * 105)
        print("                         INVENTORY ANALYSIS")
        print("=" * 105)

        print(
            f"{'Product':<25}"
            f"{'Current Stock':>16}"
            f"{'Sold':>12}"
            f"{'Returned':>12}"
            f"{'Net Reduction':>18}"
        )

        print("-" * 105)

        for row in results:

            print(
                f"{row[1]:<25}"
                f"{row[2]:>16}"
                f"{row[3]:>12}"
                f"{row[4]:>12}"
                f"{row[5]:>18}"
            )

        print("=" * 105)

        total_sold = sum(row[3] for row in results)
        total_returned = sum(row[4] for row in results)

        print(f"Total Stock Sold     : {total_sold}")
        print(f"Total Stock Returned : {total_returned}")
        print(f"Net Stock Reduction  : {total_sold - total_returned}")

        print("=" * 105)

    finally:
        cursor.close()
        conn.close()


if __name__ == "__main__":
    inventory_analysis()

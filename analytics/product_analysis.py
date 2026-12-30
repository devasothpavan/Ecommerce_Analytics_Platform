
from database.db_connection import get_connection


# ==========================================
# 1. BEST-SELLING PRODUCTS ANALYSIS
# ==========================================

def best_selling_products():

    conn = get_connection()
    cursor = conn.cursor()

    try:
        query = """
        SELECT
            p.product_id,
            p.product_name,
            SUM(oi.quantity) AS Total_Quantity_Sold
        FROM dbo.products p
        INNER JOIN dbo.order_items oi
            ON p.product_id = oi.product_id
        GROUP BY
            p.product_id,
            p.product_name
        ORDER BY
            Total_Quantity_Sold DESC;
        """

        cursor.execute(query)
        results = cursor.fetchall()

        print("=" * 55)
        print("             BEST-SELLING PRODUCTS")
        print("=" * 55)

        for row in results:
            print(f"Product ID: {row[0]}")
            print(f"Product Name: {row[1]}")
            print(f"Quantity Sold: {row[2]}")
            print("-" * 55)

    finally:
        cursor.close()
        conn.close()


# ==========================================
# 2. PRODUCT-WISE REVENUE ANALYSIS
# ==========================================

def product_revenue_analysis():

    conn = get_connection()
    cursor = conn.cursor()

    try:
        query = """
        SELECT
            p.product_id,
            p.product_name,
            SUM(oi.quantity) AS Total_Quantity_Sold,
            SUM(
                (oi.quantity * oi.unit_price) - oi.discount
            ) AS Total_Revenue
        FROM dbo.products p
        INNER JOIN dbo.order_items oi
            ON p.product_id = oi.product_id
        GROUP BY
            p.product_id,
            p.product_name
        ORDER BY
            Total_Revenue DESC;
        """

        cursor.execute(query)
        results = cursor.fetchall()

        print("\n")
        print("=" * 65)
        print("             PRODUCT REVENUE ANALYSIS")
        print("=" * 65)

        for row in results:
            print(f"Product ID: {row[0]}")
            print(f"Product Name: {row[1]}")
            print(f"Quantity Sold: {row[2]}")
            print(f"Total Revenue: ₹{row[3]:,.2f}")
            print("-" * 65)

    finally:
        cursor.close()
        conn.close()


# ==========================================
# 3. PRODUCT-WISE PROFIT ANALYSIS
# ==========================================

def product_profit_analysis():

    conn = get_connection()
    cursor = conn.cursor()

    try:
        query = """
        SELECT
            p.product_id,
            p.product_name,

            SUM(oi.quantity) AS Total_Quantity_Sold,

            SUM(
                (oi.quantity * oi.unit_price) - oi.discount
            ) AS Total_Revenue,

            SUM(
                oi.quantity * p.cost_price
            ) AS Total_Cost,

            SUM(
                (oi.quantity * oi.unit_price) - oi.discount
            ) -
            SUM(
                oi.quantity * p.cost_price
            ) AS Total_Profit

        FROM dbo.products p

        INNER JOIN dbo.order_items oi
            ON p.product_id = oi.product_id

        GROUP BY
            p.product_id,
            p.product_name

        ORDER BY
            Total_Profit DESC;
        """

        cursor.execute(query)
        results = cursor.fetchall()

        print("\n")
        print("=" * 65)
        print("             PRODUCT PROFIT ANALYSIS")
        print("=" * 65)

        for row in results:
            print(f"Product ID: {row[0]}")
            print(f"Product Name: {row[1]}")
            print(f"Quantity Sold: {row[2]}")
            print(f"Total Revenue: ₹{row[3]:,.2f}")
            print(f"Total Cost: ₹{row[4]:,.2f}")
            print(f"Total Profit: ₹{row[5]:,.2f}")
            print("-" * 65)

    finally:
        cursor.close()
        conn.close()


# ==========================================
# 4. MAIN EXECUTION
# ==========================================

if __name__ == "__main__":

    best_selling_products()

    product_revenue_analysis()

    product_profit_analysis()

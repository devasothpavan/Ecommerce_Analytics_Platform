
from database.db_connection import get_connection


# =====================================================
# STEP 1: RECORD COUNT VALIDATION
# =====================================================

def validate_record_counts():

    connection = get_connection()

    if connection is None:
        print("Unable to connect to database.")
        return

    cursor = connection.cursor()

    tables = [
        "customers",
        "products",
        "orders",
        "order_items",
        "payments",
        "shipments",
        "returns",
        "inventory"
    ]

    print("\n===================================")
    print("     DATABASE RECORD VALIDATION")
    print("===================================")

    total_records = 0

    try:

        for table in tables:

            query = f"SELECT COUNT(*) FROM dbo.{table}"

            cursor.execute(query)

            count = cursor.fetchone()[0]

            total_records += count

            print(f"{table:<15} : {count}")

        print("-----------------------------------")
        print(f"{'TOTAL RECORDS':<15} : {total_records}")
        print("===================================")
        print("Record count validation successful!")

    except Exception as error:

        print("Validation failed!")
        print("Error:", error)

    finally:

        cursor.close()
        connection.close()

        print("Database connection closed.")


# =====================================================
# STEP 2: MISSING VALUE VALIDATION
# =====================================================

def validate_missing_values():

    connection = get_connection()

    if connection is None:
        print("Unable to connect to database.")
        return

    cursor = connection.cursor()

    columns_to_check = {

        "customers": ["customer_name", "email"],

        "products": [
            "product_name",
            "selling_price",
            "cost_price"
        ],

        "orders": ["customer_id", "order_date"],

        "order_items": [
            "order_id",
            "product_id",
            "quantity",
            "unit_price"
        ],

        "payments": ["order_id", "payment_method", "amount"],

        "shipments": ["order_id", "tracking_number"],

        "returns": ["order_item_id", "return_quantity"],

        "inventory": [
            "product_id",
            "transaction_type",
            "quantity_changed"
        ]
    }

    print("\n===================================")
    print("      MISSING VALUE VALIDATION")
    print("===================================")

    try:

        total_missing = 0

        for table, columns in columns_to_check.items():

            for column in columns:

                query = f"""
                    SELECT COUNT(*)
                    FROM dbo.{table}
                    WHERE {column} IS NULL
                """

                cursor.execute(query)

                missing_count = cursor.fetchone()[0]

                total_missing += missing_count

                status = "PASS" if missing_count == 0 else "FAIL"

                print(
                    f"{table}.{column:<25} "
                    f"{missing_count:<5} {status}"
                )

        print("-----------------------------------")
        print("Total Missing Values:", total_missing)

        if total_missing == 0:
            print("All checked columns are free of NULL values!")
        else:
            print("Missing values detected!")

    except Exception as error:

        print("Validation failed!")
        print("Error:", error)

    finally:

        cursor.close()
        connection.close()

        print("Database connection closed.")


# =====================================================
# STEP 3: DUPLICATE RECORD VALIDATION
# =====================================================

def validate_duplicate_records():

    connection = get_connection()

    if connection is None:
        print("Unable to connect to database.")
        return

    cursor = connection.cursor()

    duplicate_checks = {

        "customers": ["email"],

        "shipments": ["tracking_number"]

    }

    print("\n===================================")
    print("     DUPLICATE RECORD VALIDATION")
    print("===================================")

    try:

        total_duplicates = 0

        for table, columns in duplicate_checks.items():

            for column in columns:

                query = f"""
                    SELECT COUNT(*)
                    FROM (
                        SELECT {column}
                        FROM dbo.{table}
                        WHERE {column} IS NOT NULL
                        GROUP BY {column}
                        HAVING COUNT(*) > 1
                    ) AS duplicate_records
                """

                cursor.execute(query)

                duplicate_count = cursor.fetchone()[0]

                total_duplicates += duplicate_count

                status = "PASS" if duplicate_count == 0 else "FAIL"

                print(
                    f"{table}.{column:<25} "
                    f"{duplicate_count:<5} {status}"
                )

        print("-----------------------------------")
        print("Total Duplicate Groups:", total_duplicates)

        if total_duplicates == 0:
            print("No duplicate records found!")
        else:
            print("Duplicate records detected!")

    except Exception as error:

        print("Validation failed!")
        print("Error:", error)

    finally:

        cursor.close()
        connection.close()

        print("Database connection closed.")


# =====================================================
# STEP 4: FOREIGN KEY VALIDATION
# =====================================================

def validate_foreign_keys():

    connection = get_connection()

    if connection is None:
        print("Unable to connect to database.")
        return

    cursor = connection.cursor()

    foreign_key_checks = [

        ("orders", "customer_id", "customers", "customer_id"),

        ("order_items", "order_id", "orders", "order_id"),

        ("order_items", "product_id", "products", "product_id"),

        ("payments", "order_id", "orders", "order_id"),

        ("shipments", "order_id", "orders", "order_id"),

        ("returns", "order_item_id", "order_items", "order_item_id"),

        ("inventory", "product_id", "products", "product_id")

    ]

    print("\n===================================")
    print("      FOREIGN KEY VALIDATION")
    print("===================================")

    try:

        total_invalid = 0

        for child_table, child_column, parent_table, parent_column in foreign_key_checks:

            query = f"""
                SELECT COUNT(*)
                FROM dbo.{child_table} AS child

                LEFT JOIN dbo.{parent_table} AS parent

                ON child.{child_column} = parent.{parent_column}

                WHERE parent.{parent_column} IS NULL

                AND child.{child_column} IS NOT NULL
            """

            cursor.execute(query)

            invalid_count = cursor.fetchone()[0]

            total_invalid += invalid_count

            status = "PASS" if invalid_count == 0 else "FAIL"

            print(
                f"{child_table}.{child_column} "
                f"-> {parent_table}.{parent_column} "
                f": {invalid_count} {status}"
            )

        print("-----------------------------------")
        print("Total Invalid References:", total_invalid)

        if total_invalid == 0:
            print("All foreign key references are valid!")
        else:
            print("Invalid foreign key references detected!")

    except Exception as error:

        print("Validation failed!")
        print("Error:", error)

    finally:

        cursor.close()
        connection.close()

        print("Database connection closed.")


# =====================================================
# STEP 5: DATA CONSISTENCY VALIDATION
# =====================================================

def validate_data_consistency():

    connection = get_connection()

    if connection is None:
        print("Unable to connect to database.")
        return

    cursor = connection.cursor()

    consistency_checks = {

        "Negative Product Selling Price": """
            SELECT COUNT(*)
            FROM dbo.products
            WHERE selling_price < 0
        """,

        "Negative Product Cost Price": """
            SELECT COUNT(*)
            FROM dbo.products
            WHERE cost_price < 0
        """,

        "Invalid Order Item Quantity": """
            SELECT COUNT(*)
            FROM dbo.order_items
            WHERE quantity <= 0
        """,

        "Negative Order Item Unit Price": """
            SELECT COUNT(*)
            FROM dbo.order_items
            WHERE unit_price < 0
        """,

        "Invalid Order Item Discount": """
            SELECT COUNT(*)
            FROM dbo.order_items
            WHERE discount < 0
               OR discount > (quantity * unit_price)
        """,

        "Negative Payment Amount": """
            SELECT COUNT(*)
            FROM dbo.payments
            WHERE amount < 0
        """,

        "Invalid Return Quantity": """
            SELECT COUNT(*)
            FROM dbo.returns
            WHERE return_quantity <= 0
        """
    }

    print("\n===================================")
    print("     DATA CONSISTENCY VALIDATION")
    print("===================================")

    try:

        total_invalid = 0

        for check_name, query in consistency_checks.items():

            cursor.execute(query)

            invalid_count = cursor.fetchone()[0]

            total_invalid += invalid_count

            status = "PASS" if invalid_count == 0 else "FAIL"

            print(
                f"{check_name:<38} "
                f"{invalid_count:<5} {status}"
            )

        print("-----------------------------------")
        print("Total Consistency Errors:", total_invalid)

        if total_invalid == 0:
            print("Data consistency validation successful!")
        else:
            print("Data consistency issues detected!")

    except Exception as error:

        print("Validation failed!")
        print("Error:", error)

    finally:

        cursor.close()
        connection.close()

        print("Database connection closed.")


# =====================================================
# STEP 6: BUSINESS RULE VALIDATION
# =====================================================

def validate_business_rules():

    connection = get_connection()

    if connection is None:
        print("Unable to connect to database.")
        return

    cursor = connection.cursor()

    print("\n===================================")
    print("      BUSINESS RULE VALIDATION")
    print("===================================")

    try:

        # BUSINESS RULE 1:
        # Payment amount should match the order total.

        payment_query = """

            WITH OrderTotals AS (

                SELECT
                    order_id,
                    SUM(
                        quantity * unit_price
                        - COALESCE(discount, 0)
                    ) AS order_total

                FROM dbo.order_items

                GROUP BY order_id

            ),

            PaymentTotals AS (

                SELECT
                    order_id,
                    SUM(amount) AS payment_total

                FROM dbo.payments

                GROUP BY order_id

            )

            SELECT COUNT(*)

            FROM OrderTotals AS O

            INNER JOIN PaymentTotals AS P

            ON O.order_id = P.order_id

            WHERE ABS(O.order_total - P.payment_total) > 0.01

        """

        cursor.execute(payment_query)

        payment_errors = cursor.fetchone()[0]

        payment_status = (
            "PASS" if payment_errors == 0 else "FAIL"
        )

        print(
            f"Payment and Order Total Match: "
            f"{payment_errors} {payment_status}"
        )


        # BUSINESS RULE 2:
        # Total returned quantity must not exceed
        # the original ordered quantity.

        return_query = """

            WITH ReturnedQuantities AS (

                SELECT
                    order_item_id,
                    SUM(return_quantity) AS total_returned

                FROM dbo.returns

                GROUP BY order_item_id

            )

            SELECT COUNT(*)

            FROM ReturnedQuantities AS R

            INNER JOIN dbo.order_items AS O

            ON R.order_item_id = O.order_item_id

            WHERE R.total_returned > O.quantity

        """

        cursor.execute(return_query)

        return_errors = cursor.fetchone()[0]

        return_status = (
            "PASS" if return_errors == 0 else "FAIL"
        )

        print(
            f"Returned Quantity Rule: "
            f"{return_errors} {return_status}"
        )


        total_errors = payment_errors + return_errors

        print("-----------------------------------")
        print("Total Business Rule Errors:", total_errors)

        if total_errors == 0:
            print("Business rule validation successful!")
        else:
            print("Business rule violations detected!")

    except Exception as error:

        print("Validation failed!")
        print("Error:", error)

    finally:

        cursor.close()
        connection.close()

        print("Database connection closed.")


# =====================================================
# MAIN PROGRAM
# =====================================================

if __name__ == "__main__":

    validate_record_counts()

    validate_missing_values()

    validate_duplicate_records()

    validate_foreign_keys()

    validate_data_consistency()

    validate_business_rules()

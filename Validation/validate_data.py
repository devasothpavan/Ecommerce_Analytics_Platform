
from database.db_connection import get_connection


# =====================================================
# COMMON DATABASE VALIDATION FUNCTION
# =====================================================

def run_validation(query, params=None):
    connection = get_connection()

    if connection is None:
        print("Unable to connect to database.")
        return None

    cursor = None

    try:
        cursor = connection.cursor()
        cursor.execute(query, params or ())
        result = cursor.fetchone()[0]
        return result

    except Exception as error:
        print("Validation query failed:", error)
        return None

    finally:
        if cursor:
            cursor.close()

        connection.close()


def print_validation_result(name, count):
    if count is None:
        print(f"{name:<45} ERROR")
        return

    status = "PASS" if count == 0 else "FAIL"
    print(f"{name:<45} {count:<8} {status}")


# =====================================================
# STEP 1: RECORD COUNT VALIDATION
# =====================================================

def validate_record_counts():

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

    for table in tables:

        query = f"SELECT COUNT(*) FROM dbo.{table}"
        count = run_validation(query)

        if count is None:
            print(f"{table:<15} : ERROR")
            continue

        total_records += count
        print(f"{table:<15} : {count}")

    print("-----------------------------------")
    print(f"{'TOTAL RECORDS':<15} : {total_records}")
    print("===================================")


# =====================================================
# STEP 2: MISSING VALUE VALIDATION
# =====================================================

def validate_missing_values():

    columns_to_check = {

        "customers": {
            "customer_name": "text",
            "email": "text"
        },

        "products": {
            "product_name": "text",
            "selling_price": "other",
            "cost_price": "other"
        },

        "orders": {
            "customer_id": "other",
            "order_date": "other"
        },

        "order_items": {
            "order_id": "other",
            "product_id": "other",
            "quantity": "other",
            "unit_price": "other"
        },

        "payments": {
            "order_id": "other",
            "payment_method": "text",
            "amount": "other"
        },

        "shipments": {
            "order_id": "other",
            "tracking_number": "text"
        },

        "returns": {
            "order_item_id": "other",
            "return_quantity": "other"
        },

        "inventory": {
            "product_id": "other",
            "transaction_type": "text",
            "quantity_changed": "other"
        }
    }

    print("\n===================================")
    print("      MISSING VALUE VALIDATION")
    print("===================================")

    total_missing = 0

    for table, columns in columns_to_check.items():

        for column, column_type in columns.items():

            condition = f"{column} IS NULL"

            if column_type == "text":
                condition += (
                    f" OR LTRIM(RTRIM({column})) = ''"
                )

            query = f"""
                SELECT COUNT(*)
                FROM dbo.{table}
                WHERE {condition}
            """

            count = run_validation(query)

            print_validation_result(
                f"{table}.{column}",
                count
            )

            if count is not None:
                total_missing += count

    print("-----------------------------------")
    print("Total Missing Values:", total_missing)


# =====================================================
# STEP 3: DUPLICATE RECORD VALIDATION
# =====================================================

def validate_duplicate_records():

    duplicate_checks = {

        "customers": ["email"],

        "shipments": ["tracking_number"]

    }

    print("\n===================================")
    print("     DUPLICATE RECORD VALIDATION")
    print("===================================")

    total_duplicate_groups = 0
    total_extra_records = 0

    for table, columns in duplicate_checks.items():

        for column in columns:

            query = f"""
                SELECT
                    COUNT(*) AS duplicate_groups,
                    COALESCE(SUM(duplicate_count - 1), 0)
                FROM
                (
                    SELECT COUNT(*) AS duplicate_count
                    FROM dbo.{table}
                    WHERE {column} IS NOT NULL
                      AND LTRIM(RTRIM({column})) <> ''
                    GROUP BY LOWER(LTRIM(RTRIM({column})))
                    HAVING COUNT(*) > 1
                ) AS duplicate_records
            """

            connection = get_connection()

            if connection is None:
                print(f"{table}.{column}: ERROR")
                continue

            cursor = None

            try:
                cursor = connection.cursor()
                cursor.execute(query)

                result = cursor.fetchone()

                groups = result[0]
                extra_records = result[1]

                total_duplicate_groups += groups
                total_extra_records += extra_records

                status = "PASS" if groups == 0 else "FAIL"

                print(
                    f"{table}.{column:<25} "
                    f"Groups: {groups} | "
                    f"Extra records: {extra_records} | "
                    f"{status}"
                )

            except Exception as error:
                print("Duplicate validation failed:", error)

            finally:
                if cursor:
                    cursor.close()

                connection.close()

    print("-----------------------------------")
    print("Total Duplicate Groups:", total_duplicate_groups)
    print("Total Extra Duplicate Records:", total_extra_records)


# =====================================================
# STEP 4: FOREIGN KEY VALIDATION
# =====================================================

def validate_foreign_keys():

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

        count = run_validation(query)

        print_validation_result(
            f"{child_table}.{child_column} -> {parent_table}",
            count
        )

        if count is not None:
            total_invalid += count

    print("-----------------------------------")
    print("Total Invalid References:", total_invalid)


# =====================================================
# STEP 5: DATA CONSISTENCY VALIDATION
# =====================================================

def validate_data_consistency():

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

    total_invalid = 0

    for check_name, query in consistency_checks.items():

        count = run_validation(query)

        print_validation_result(check_name, count)

        if count is not None:
            total_invalid += count

    print("-----------------------------------")
    print("Total Consistency Errors:", total_invalid)


# =====================================================
# STEP 6: BUSINESS RULE VALIDATION
# =====================================================

def validate_business_rules():

    print("\n===================================")
    print("      BUSINESS RULE VALIDATION")
    print("===================================")

    # BUSINESS RULE 1:
    # Completed payment total should match order total.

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

        CompletedPaymentTotals AS (

            SELECT
                order_id,
                SUM(amount) AS payment_total

            FROM dbo.payments

            WHERE payment_status = 'Completed'

            GROUP BY order_id

        )

        SELECT COUNT(*)

        FROM OrderTotals AS O

        INNER JOIN CompletedPaymentTotals AS P

        ON O.order_id = P.order_id

        WHERE ABS(O.order_total - P.payment_total) > 0.01

    """

    payment_errors = run_validation(payment_query)

    print_validation_result(
        "Completed Payment and Order Total Match",
        payment_errors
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

    return_errors = run_validation(return_query)

    print_validation_result(
        "Returned Quantity Does Not Exceed Ordered Quantity",
        return_errors
    )

    if payment_errors is not None and return_errors is not None:

        total_errors = payment_errors + return_errors

        print("-----------------------------------")
        print("Total Business Rule Errors:", total_errors)


# =====================================================
# MAIN PROGRAM
# =====================================================

if __name__ == "__main__":

    print("\n")
    print("=" * 60)
    print("          E-COMMERCE DATA VALIDATION")
    print("=" * 60)

    validate_record_counts()

    validate_missing_values()

    validate_duplicate_records()

    validate_foreign_keys()

    validate_data_consistency()

    validate_business_rules()

    print("\n")
    print("=" * 60)
    print("          VALIDATION COMPLETED")
    print("=" * 60)

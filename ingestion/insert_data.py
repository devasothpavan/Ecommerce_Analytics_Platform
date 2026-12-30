
from database.db_connection import get_connection
from ingestion.generate_orders import generate_orders


def insert_generated_data():

    # Generate new records
    generated_data = generate_orders()

    if not generated_data:
        print("Data generation failed.")
        return

    orders, order_items, payments, shipments = generated_data

    connection = get_connection()

    if connection is None:
        return

    cursor = connection.cursor()

    try:

        # Map Python order numbers to actual SQL Server order IDs
        order_id_map = {}

        # STEP 1: Insert Orders
        for order in orders:

            cursor.execute("""
                INSERT INTO dbo.orders
                (
                    customer_id,
                    order_date,
                    payment_method,
                    order_status,
                    shipping_region
                )
                OUTPUT INSERTED.order_id
                VALUES (?, ?, ?, ?, ?)
            """,
                order["customer_id"],
                order["order_date"],
                order["payment_method"],
                order["order_status"],
                order["shipping_region"]
            )

            actual_order_id = cursor.fetchone()[0]

            order_id_map[order["order_number"]] = actual_order_id

        print("Orders inserted:", len(orders))

        # STEP 2: Insert Order Items
        for item in order_items:

            actual_order_id = order_id_map[item["order_number"]]

            cursor.execute("""
                INSERT INTO dbo.order_items
                (
                    order_id,
                    product_id,
                    quantity,
                    unit_price,
                    discount
                )
                VALUES (?, ?, ?, ?, ?)
            """,
                actual_order_id,
                item["product_id"],
                item["quantity"],
                item["unit_price"],
                item["discount"]
            )

        print("Order items inserted:", len(order_items))

        # STEP 3: Insert Payments
        for payment in payments:

            actual_order_id = order_id_map[payment["order_number"]]

            cursor.execute("""
                INSERT INTO dbo.payments
                (
                    order_id,
                    payment_date,
                    payment_method,
                    amount,
                    payment_status
                )
                VALUES (?, ?, ?, ?, ?)
            """,
                actual_order_id,
                payment["payment_date"],
                payment["payment_method"],
                payment["amount"],
                payment["payment_status"]
            )

        print("Payments inserted:", len(payments))

        # STEP 4: Insert Shipments
        for shipment in shipments:

            actual_order_id = order_id_map[shipment["order_number"]]

            cursor.execute("""
                INSERT INTO dbo.shipments
                (
                    order_id,
                    courier_name,
                    tracking_number,
                    shipping_date,
                    expected_delivery_date,
                    actual_delivery_date,
                    shipping_status
                )
                VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
                actual_order_id,
                shipment["courier_name"],
                shipment["tracking_number"],
                shipment["shipping_date"],
                shipment["expected_delivery_date"],
                shipment["actual_delivery_date"],
                shipment["shipping_status"]
            )

        print("Shipments inserted:", len(shipments))

        # Commit all insertions together
        connection.commit()

        print("\nAll generated records inserted successfully!")

    except Exception as error:

        connection.rollback()

        print("\nData insertion failed!")
        print("Error:", error)
        print("All changes have been rolled back.")

    finally:

        cursor.close()
        connection.close()

        print("Database connection closed.")


if __name__ == "__main__":

    insert_generated_data()

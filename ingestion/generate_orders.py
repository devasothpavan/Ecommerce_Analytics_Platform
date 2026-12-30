
import random
from datetime import timedelta
from decimal import Decimal

from faker import Faker
from database.db_connection import get_connection

fake = Faker()

# Number of orders to generate
NUMBER_OF_ORDERS = 10


def fetch_existing_data():

    connection = get_connection()

    if connection is None:
        return None, None

    cursor = connection.cursor()

    # Fetch existing customer IDs
    cursor.execute("SELECT customer_id FROM dbo.customers")
    customers = [row[0] for row in cursor.fetchall()]

    # Fetch existing products and their prices
    cursor.execute("""
        SELECT product_id, selling_price
        FROM dbo.products
    """)
    products = cursor.fetchall()

    cursor.close()
    connection.close()

    return customers, products


def generate_orders():

    customers, products = fetch_existing_data()

    if not customers or not products:
        print("Customers or products are not available!")
        return

    orders = []
    order_items = []
    payments = []
    shipments = []

    payment_methods = [
        "UPI",
        "Credit Card",
        "Debit Card",
        "Cash on Delivery"
    ]

    order_statuses = [
        "Delivered",
        "Shipped",
        "Processing",
        "Pending"
    ]

    for order_number in range(1, NUMBER_OF_ORDERS + 1):

        # Select an existing customer
        customer_id = random.choice(customers)

        # Generate order details
        order_date = fake.date_time_between(
            start_date="-30d",
            end_date="now"
        )

        payment_method = random.choice(payment_methods)
        order_status = random.choice(order_statuses)

        orders.append({
            "order_number": order_number,
            "customer_id": customer_id,
            "order_date": order_date,
            "payment_method": payment_method,
            "order_status": order_status,
            "shipping_region": fake.random_element(
                ["North", "South", "East", "West"]
            )
        })

        # Generate 1 to 3 products for each order
        selected_products = random.sample(
            products,
            k=random.randint(1, min(3, len(products)))
        )

        order_total = Decimal("0.00")

        for product_id, selling_price in selected_products:

            quantity = random.randint(1, 3)

            gross_amount = selling_price * quantity

            discount = (
                gross_amount *
                Decimal(str(random.uniform(0, 0.10)))
            ).quantize(Decimal("0.01"))

            item_total = gross_amount - discount
            order_total += item_total

            order_items.append({
                "order_number": order_number,
                "product_id": product_id,
                "quantity": quantity,
                "unit_price": selling_price,
                "discount": discount
            })

        # Generate payment information
        payment_status = (
            "Pending" if order_status == "Pending"
            else "Completed"
        )

        payments.append({
            "order_number": order_number,
            "payment_date": order_date + timedelta(minutes=10),
            "payment_method": payment_method,
            "amount": order_total,
            "payment_status": payment_status
        })

        # Generate shipment information
        shipping_date = None
        actual_delivery_date = None

        if order_status in ["Shipped", "Delivered"]:
            shipping_date = order_date + timedelta(days=1)

        if order_status == "Delivered":
            actual_delivery_date = order_date + timedelta(days=3)

        shipment_status = {
            "Delivered": "Delivered",
            "Shipped": "In Transit",
            "Processing": "Processing",
            "Pending": "Processing"
        }[order_status]

        shipments.append({
            "order_number": order_number,
            "courier_name": fake.random_element([
                "Blue Dart",
                "Delhivery",
                "DTDC",
                "Ekart"
            ]),
            "tracking_number": fake.unique.bothify(
                text="TRK-########"
            ),
            "shipping_date": shipping_date,
            "expected_delivery_date": order_date + timedelta(days=5),
            "actual_delivery_date": actual_delivery_date,
            "shipping_status": shipment_status
        })

    return orders, order_items, payments, shipments


if __name__ == "__main__":

    generated_data = generate_orders()

    if generated_data:

        orders, order_items, payments, shipments = generated_data

        print("\nORDER GENERATION COMPLETED")
        print("--------------------------")

        print("Total Orders:", len(orders))
        print("Total Order Items:", len(order_items))
        print("Total Payments:", len(payments))
        print("Total Shipments:", len(shipments))

        print("\nFirst Generated Order:")
        print(orders[0])

        print("\nFirst Generated Order Item:")
        print(order_items[0])

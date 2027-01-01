
import streamlit as st
import pandas as pd
import plotly.express as px

from database.db_connection import get_connection


# ==================================================
# PAGE CONFIGURATION
# ==================================================

st.set_page_config(
    page_title="Operations Analytics",
    page_icon="⚙️",
    layout="wide"
)

st.title("⚙️ Operations Analytics Dashboard")

st.write(
    "Monitor order operations, cancellations, returns, "
    "regional performance and shipment activities."
)


# ==================================================
# DATABASE CONNECTION
# ==================================================

@st.cache_data(ttl=60)
def fetch_data(query):

    connection = get_connection()

    if connection is None:
        return pd.DataFrame()

    try:
        cursor = connection.cursor()
        cursor.execute(query)

        columns = [column[0] for column in cursor.description]
        rows = cursor.fetchall()

        return pd.DataFrame.from_records(rows, columns=columns)

    except Exception as error:
        st.error(f"Database query failed: {error}")
        return pd.DataFrame()

    finally:
        connection.close()


# ==================================================
# 1. OPERATIONS KPI
# ==================================================

kpi_query = """

SELECT

    (SELECT COUNT(*)
     FROM dbo.orders) AS Total_Orders,

    (SELECT COUNT(*)
     FROM dbo.orders
     WHERE order_status = 'Cancelled') AS Cancelled_Orders,

    (SELECT COUNT(*)
     FROM dbo.returns) AS Total_Returns,

    (SELECT COUNT(*)
     FROM dbo.shipments
     WHERE shipping_status = 'Delivered') AS Delivered_Shipments,

    (SELECT COUNT(*)
     FROM dbo.shipments) AS Total_Shipments;

"""


# ==================================================
# 2. ORDER STATUS ANALYSIS
# ==================================================

order_status_query = """

SELECT

    order_status,
    COUNT(*) AS Total_Orders

FROM dbo.orders

GROUP BY order_status

ORDER BY Total_Orders DESC;

"""


# ==================================================
# 3. CANCELLATION ANALYSIS
# ==================================================

cancellation_query = """

SELECT

    COUNT(*) AS Total_Orders,

    SUM(
        CASE
            WHEN order_status = 'Cancelled' THEN 1
            ELSE 0
        END
    ) AS Cancelled_Orders

FROM dbo.orders;

"""


# ==================================================
# 4. RETURNS ANALYSIS
# ==================================================

returns_query = """

SELECT

    return_reason,
    return_status,

    COUNT(*) AS Total_Returns,

    SUM(return_quantity) AS Returned_Quantity,

    SUM(refund_amount) AS Total_Refund_Amount

FROM dbo.returns

GROUP BY
    return_reason,
    return_status

ORDER BY Total_Returns DESC;

"""


# ==================================================
# 5. REGIONAL PERFORMANCE
# ==================================================

regional_query = """

SELECT

    o.shipping_region AS Region,

    COUNT(DISTINCT o.order_id) AS Total_Orders,

    SUM(oi.quantity) AS Quantity_Sold,

    SUM(
        (oi.quantity * oi.unit_price) - oi.discount
    ) AS Total_Revenue

FROM dbo.orders o

INNER JOIN dbo.order_items oi
    ON o.order_id = oi.order_id

WHERE EXISTS
(
    SELECT 1
    FROM dbo.payments p
    WHERE p.order_id = o.order_id
      AND p.payment_status = 'Completed'
)

GROUP BY o.shipping_region

ORDER BY Total_Revenue DESC;

"""


# ==================================================
# 6. SHIPMENT ANALYSIS
# ==================================================

shipment_query = """

SELECT

    shipping_status,

    COUNT(*) AS Total_Shipments,

    SUM(
        CASE
            WHEN shipping_status = 'Delivered'
             AND actual_delivery_date > expected_delivery_date
            THEN 1
            ELSE 0
        END
    ) AS Late_Deliveries

FROM dbo.shipments

GROUP BY shipping_status

ORDER BY Total_Shipments DESC;

"""


# ==================================================
# 7. SHIPMENT DETAILS
# ==================================================

shipment_details_query = """

SELECT

    s.shipment_id,
    s.order_id,
    s.courier_name,
    s.shipping_status,
    s.shipping_date,
    s.expected_delivery_date,
    s.actual_delivery_date,

    CASE

        WHEN s.shipping_status = 'Delivered'
         AND s.actual_delivery_date > s.expected_delivery_date
            THEN 'Late Delivery'

        WHEN s.shipping_status = 'Delivered'
            THEN 'Delivered On Time'

        ELSE 'Not Delivered'

    END AS Delivery_Performance

FROM dbo.shipments s

ORDER BY s.shipping_date DESC;

"""


# ==================================================
# LOAD ALL DATA
# ==================================================

kpi_data = fetch_data(kpi_query)

order_data = fetch_data(order_status_query)

cancellation_data = fetch_data(cancellation_query)

returns_data = fetch_data(returns_query)

regional_data = fetch_data(regional_query)

shipment_data = fetch_data(shipment_query)

shipment_details = fetch_data(shipment_details_query)


# ==================================================
# DISPLAY DASHBOARD
# ==================================================

if kpi_data.empty:

    st.warning("Operations data is not available.")

else:

    kpi = kpi_data.iloc[0]


    # ==================================================
    # KPI CARDS
    # ==================================================

    st.subheader("Operations Overview")

    col1, col2, col3, col4, col5 = st.columns(5)

    col1.metric(
        "Total Orders",
        int(kpi["Total_Orders"] or 0)
    )

    col2.metric(
        "Cancelled Orders",
        int(kpi["Cancelled_Orders"] or 0)
    )

    col3.metric(
        "Total Returns",
        int(kpi["Total_Returns"] or 0)
    )

    col4.metric(
        "Delivered Shipments",
        int(kpi["Delivered_Shipments"] or 0)
    )

    col5.metric(
        "Total Shipments",
        int(kpi["Total_Shipments"] or 0)
    )


    st.divider()


    # ==================================================
    # ORDER STATUS ANALYSIS
    # ==================================================

    st.subheader("Order Status Analysis")

    if not order_data.empty:

        col1, col2 = st.columns(2)

        with col1:

            order_chart = px.pie(
                order_data,
                names="order_status",
                values="Total_Orders",
                title="Order Status Distribution",
                hole=0.4
            )

            st.plotly_chart(
                order_chart,
                use_container_width=True
            )

        with col2:

            order_bar = px.bar(
                order_data,
                x="order_status",
                y="Total_Orders",
                color="order_status",
                title="Orders by Status"
            )

            st.plotly_chart(
                order_bar,
                use_container_width=True
            )

        st.dataframe(
            order_data,
            use_container_width=True,
            hide_index=True
        )

    else:

        st.info("No order status records available.")


    st.divider()


    # ==================================================
    # CANCELLATION ANALYSIS
    # ==================================================

    st.subheader("Order Cancellation Analysis")

    if not cancellation_data.empty:

        cancellation = cancellation_data.iloc[0]

        total_orders = int(cancellation["Total_Orders"] or 0)

        cancelled_orders = int(
            cancellation["Cancelled_Orders"] or 0
        )

        if total_orders > 0:

            cancellation_rate = (
                cancelled_orders / total_orders
            ) * 100

        else:

            cancellation_rate = 0

        col1, col2, col3 = st.columns(3)

        col1.metric(
            "Total Orders",
            total_orders
        )

        col2.metric(
            "Cancelled Orders",
            cancelled_orders
        )

        col3.metric(
            "Cancellation Rate",
            f"{cancellation_rate:.2f}%"
        )


    st.divider()


    # ==================================================
    # RETURNS ANALYSIS
    # ==================================================

    st.subheader("Returns and Refund Analysis")

    if not returns_data.empty:

        total_returns = returns_data["Total_Returns"].sum()

        returned_quantity = returns_data[
            "Returned_Quantity"
        ].sum()

        total_refunds = returns_data[
            "Total_Refund_Amount"
        ].sum()

        col1, col2, col3 = st.columns(3)

        col1.metric(
            "Return Records",
            int(total_returns or 0)
        )

        col2.metric(
            "Returned Quantity",
            int(returned_quantity or 0)
        )

        col3.metric(
            "Refund Amount",
            f"₹{total_refunds:,.2f}"
        )


        col1, col2 = st.columns(2)

        with col1:

            return_chart = px.bar(
                returns_data,
                x="return_reason",
                y="Total_Returns",
                color="return_status",
                title="Returns by Reason and Status"
            )

            st.plotly_chart(
                return_chart,
                use_container_width=True
            )

        with col2:

            refund_chart = px.bar(
                returns_data,
                x="return_status",
                y="Total_Refund_Amount",
                color="return_status",
                title="Refund Amount by Return Status"
            )

            st.plotly_chart(
                refund_chart,
                use_container_width=True
            )


        st.dataframe(
            returns_data,
            use_container_width=True,
            hide_index=True
        )

    else:

        st.info("No return records available.")


    st.divider()


    # ==================================================
    # REGIONAL PERFORMANCE
    # ==================================================

    st.subheader("Regional Sales Performance")

    if not regional_data.empty:

        col1, col2 = st.columns(2)

        with col1:

            regional_revenue_chart = px.bar(
                regional_data,
                x="Region",
                y="Total_Revenue",
                color="Region",
                title="Revenue by Region"
            )

            st.plotly_chart(
                regional_revenue_chart,
                use_container_width=True
            )

        with col2:

            regional_orders_chart = px.bar(
                regional_data,
                x="Region",
                y="Total_Orders",
                color="Region",
                title="Orders by Region"
            )

            st.plotly_chart(
                regional_orders_chart,
                use_container_width=True
            )


        st.dataframe(
            regional_data,
            use_container_width=True,
            hide_index=True
        )

    else:

        st.info("No regional sales records available.")


    st.divider()


    # ==================================================
    # SHIPMENT ANALYSIS
    # ==================================================

    st.subheader("Shipment Performance")

    if not shipment_data.empty:

        shipment_chart = px.bar(
            shipment_data,
            x="shipping_status",
            y="Total_Shipments",
            color="shipping_status",
            title="Shipments by Status"
        )

        st.plotly_chart(
            shipment_chart,
            use_container_width=True
        )

        st.dataframe(
            shipment_data,
            use_container_width=True,
            hide_index=True
        )


    # ==================================================
    # SHIPMENT DETAILS
    # ==================================================

    st.subheader("Shipment Details")

    if not shipment_details.empty:

        st.dataframe(
            shipment_details,
            use_container_width=True,
            hide_index=True
        )

    else:

        st.info("No shipment details available.")


# ==================================================
# FOOTER
# ==================================================

st.divider()

st.caption(
    "E-commerce Analytics Platform | Operations Analytics"
)

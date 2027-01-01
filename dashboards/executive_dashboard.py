import streamlit as st
import pandas as pd
import plotly.express as px

from database.db_connection import get_connection


# --------------------------------------------------
# DATABASE QUERY FUNCTION
# --------------------------------------------------

@st.cache_data(ttl=60)
def fetch_data(query, params=()):

    conn = get_connection()

    if conn is None:
        raise ConnectionError("Unable to connect to SQL Server.")

    cursor = conn.cursor()

    try:
        cursor.execute(query, params)

        columns = [column[0] for column in cursor.description]
        rows = cursor.fetchall()

        return pd.DataFrame.from_records(rows, columns=columns)

    finally:
        cursor.close()
        conn.close()


# --------------------------------------------------
# DASHBOARD TITLE
# --------------------------------------------------

st.title("📊 E-commerce Analytics Dashboard")

st.markdown("### Executive Overview")

st.caption(
    "Monitor revenue, profitability, orders and customer performance."
)

st.divider()


# --------------------------------------------------
# GET AVAILABLE DATE RANGE
# --------------------------------------------------

date_query = """

SELECT
    MIN(CAST(order_date AS DATE)) AS Min_Date,
    MAX(CAST(order_date AS DATE)) AS Max_Date

FROM dbo.orders;

"""

try:

    date_data = fetch_data(date_query)

    if date_data.empty or pd.isna(date_data.iloc[0]["Min_Date"]):
        st.warning("No order date records are available.")
        st.stop()

    min_date = pd.to_datetime(
        date_data.iloc[0]["Min_Date"]
    ).date()

    max_date = pd.to_datetime(
        date_data.iloc[0]["Max_Date"]
    ).date()

except Exception as error:

    st.error(f"Date loading failed: {error}")
    st.stop()


# --------------------------------------------------
# DATE FILTER
# --------------------------------------------------

st.subheader("📅 Filter Dashboard by Date")

col1, col2 = st.columns(2)

with col1:

    start_date = st.date_input(
        "Start Date",
        value=min_date,
        min_value=min_date,
        max_value=max_date,
        key="executive_start_date"
    )

with col2:

    end_date = st.date_input(
        "End Date",
        value=max_date,
        min_value=min_date,
        max_value=max_date,
        key="executive_end_date"
    )

if start_date > end_date:

    st.error("Start Date cannot be later than End Date.")
    st.stop()

date_params = (start_date, end_date)

st.caption(
    f"Showing dashboard data from {start_date} to {end_date}"
)

st.divider()


# --------------------------------------------------
# KEY PERFORMANCE INDICATORS
# --------------------------------------------------

metrics_query = """

SELECT

    (
        SELECT COALESCE(SUM(pay.amount), 0)

        FROM dbo.payments pay

        INNER JOIN dbo.orders o
            ON pay.order_id = o.order_id

        WHERE pay.payment_status = 'Completed'
          AND o.order_date >= ?
          AND o.order_date < DATEADD(DAY, 1, ?)

    ) AS Total_Revenue,


    (
        SELECT COALESCE(
            SUM(
                (oi.quantity * oi.unit_price)
                - COALESCE(oi.discount, 0)
                - (oi.quantity * p.cost_price)
            ), 0
        )

        FROM dbo.order_items oi

        INNER JOIN dbo.products p
            ON oi.product_id = p.product_id

        INNER JOIN dbo.orders o
            ON oi.order_id = o.order_id

        WHERE o.order_date >= ?
          AND o.order_date < DATEADD(DAY, 1, ?)

          AND EXISTS (
              SELECT 1

              FROM dbo.payments pay

              WHERE pay.order_id = o.order_id
                AND pay.payment_status = 'Completed'
          )

    ) AS Gross_Profit,


    (
        SELECT COUNT(*)

        FROM dbo.orders

        WHERE order_date >= ?
          AND order_date < DATEADD(DAY, 1, ?)

    ) AS Total_Orders,


    (
        SELECT COUNT(DISTINCT customer_id)

        FROM dbo.orders

        WHERE order_date >= ?
          AND order_date < DATEADD(DAY, 1, ?)

    ) AS Total_Customers;

"""


# --------------------------------------------------
# ORDER STATUS ANALYSIS
# --------------------------------------------------

order_status_query = """

SELECT

    order_status,

    COUNT(*) AS Total_Orders

FROM dbo.orders

WHERE order_date >= ?
  AND order_date < DATEADD(DAY, 1, ?)

GROUP BY order_status

ORDER BY Total_Orders DESC;

"""


# --------------------------------------------------
# TOP 10 CUSTOMERS
# --------------------------------------------------

customer_query = """

SELECT TOP 10

    c.customer_name AS Customer_Name,

    COUNT(DISTINCT o.order_id) AS Total_Orders,

    SUM(
        (oi.quantity * oi.unit_price)
        - COALESCE(oi.discount, 0)
    ) AS Total_Spent

FROM dbo.customers c

INNER JOIN dbo.orders o
    ON c.customer_id = o.customer_id

INNER JOIN dbo.order_items oi
    ON o.order_id = oi.order_id

WHERE o.order_date >= ?
  AND o.order_date < DATEADD(DAY, 1, ?)

  AND EXISTS (

      SELECT 1

      FROM dbo.payments pay

      WHERE pay.order_id = o.order_id
        AND pay.payment_status = 'Completed'

  )

GROUP BY
    c.customer_id,
    c.customer_name

ORDER BY Total_Spent DESC;

"""


# --------------------------------------------------
# FETCH DATABASE RESULTS
# --------------------------------------------------

try:

    metrics_params = (
        start_date, end_date,
        start_date, end_date,
        start_date, end_date,
        start_date, end_date
    )

    metrics = fetch_data(
        metrics_query,
        metrics_params
    )

    order_status = fetch_data(
        order_status_query,
        date_params
    )

    top_customers = fetch_data(
        customer_query,
        date_params
    )

except Exception as error:

    st.error(f"Dashboard data loading failed: {error}")
    st.stop()


# --------------------------------------------------
# DISPLAY KPI CARDS
# --------------------------------------------------

st.subheader("Key Performance Indicators")

if not metrics.empty:

    data = metrics.iloc[0]

    total_revenue = float(data["Total_Revenue"] or 0)
    gross_profit = float(data["Gross_Profit"] or 0)
    total_orders = int(data["Total_Orders"] or 0)
    total_customers = int(data["Total_Customers"] or 0)

    col1, col2, col3, col4 = st.columns(4)

    col1.metric(
        label="Total Revenue",
        value=f"₹{total_revenue:,.2f}"
    )

    col2.metric(
        label="Gross Profit",
        value=f"₹{gross_profit:,.2f}"
    )

    col3.metric(
        label="Total Orders",
        value=f"{total_orders:,}"
    )

    col4.metric(
        label="Total Customers",
        value=f"{total_customers:,}"
    )

else:

    st.info("No KPI data available for this period.")


st.divider()


# --------------------------------------------------
# ORDER STATUS CHART
# --------------------------------------------------

st.subheader("Order Status Distribution")

if not order_status.empty:

    fig = px.pie(
        order_status,
        names="order_status",
        values="Total_Orders",
        hole=0.45,
        title="Orders by Status"
    )

    fig.update_layout(
        legend_title="Order Status",
        height=400
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )

else:

    st.info("No order status data available for this period.")


st.divider()


# --------------------------------------------------
# TOP CUSTOMER TABLE
# --------------------------------------------------

st.subheader("Top 10 Customers")

if not top_customers.empty:

    display_customers = top_customers.copy()

    display_customers["Total_Spent"] = (
        display_customers["Total_Spent"]
        .apply(lambda value: f"₹{value:,.2f}")
    )

    st.dataframe(
        display_customers,
        use_container_width=True,
        hide_index=True
    )

else:

    st.info("No customer purchasing data available for this period.")


# --------------------------------------------------
# FOOTER
# --------------------------------------------------

st.divider()

st.caption(
    "E-commerce Analytics Platform | Executive Overview"
)
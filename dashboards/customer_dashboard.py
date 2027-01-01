import streamlit as st
import pandas as pd
import plotly.express as px

from database.db_connection import get_connection


# --------------------------------------------------
# DATABASE FUNCTION
# --------------------------------------------------

@st.cache_data(ttl=60)
def fetch_data(query, params=()):

    conn = get_connection()

    if conn is None:
        raise ConnectionError("SQL Server connection failed.")

    cursor = conn.cursor()

    try:

        cursor.execute(query, params)

        columns = [
            column[0]
            for column in cursor.description
        ]

        rows = cursor.fetchall()

        return pd.DataFrame.from_records(
            rows,
            columns=columns
        )

    finally:

        cursor.close()
        conn.close()


# --------------------------------------------------
# DASHBOARD TITLE
# --------------------------------------------------

st.title("👥 Customer Analytics Dashboard")

st.write(
    "Understand customer purchasing patterns, "
    "spending behaviour and customer contribution."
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

st.subheader("📅 Filter Customers by Date")

col1, col2 = st.columns(2)

with col1:

    start_date = st.date_input(
        "Start Date",
        value=min_date,
        min_value=min_date,
        max_value=max_date,
        key="customer_start_date"
    )

with col2:

    end_date = st.date_input(
        "End Date",
        value=max_date,
        min_value=min_date,
        max_value=max_date,
        key="customer_end_date"
    )

if start_date > end_date:

    st.error("Start Date cannot be later than End Date.")
    st.stop()

date_params = (start_date, end_date)

st.caption(
    f"Showing customer data from {start_date} to {end_date}"
)

st.divider()


# --------------------------------------------------
# CUSTOMER KPI QUERY
# --------------------------------------------------

customer_kpi_query = """

SELECT

    COUNT(DISTINCT o.customer_id) AS Total_Customers,

    COUNT(
        DISTINCT CASE
            WHEN EXISTS (

                SELECT 1

                FROM dbo.payments p

                WHERE p.order_id = o.order_id
                  AND p.payment_status = 'Completed'

            )
            THEN o.customer_id
        END
    ) AS Customers_With_Completed_Payments

FROM dbo.orders o

WHERE o.order_date >= ?
  AND o.order_date < DATEADD(DAY, 1, ?);

"""


# --------------------------------------------------
# CUSTOMER PURCHASING QUERY
# --------------------------------------------------

customer_query = """

SELECT

    c.customer_id,

    c.customer_name,

    COUNT(DISTINCT o.order_id) AS Total_Orders,

    SUM(
        (oi.quantity * oi.unit_price)
        - COALESCE(oi.discount, 0)
    ) AS Total_Spent,

    SUM(
        (oi.quantity * oi.unit_price)
        - COALESCE(oi.discount, 0)
    ) / NULLIF(
        COUNT(DISTINCT o.order_id), 0
    ) AS Average_Order_Value

FROM dbo.customers c

INNER JOIN dbo.orders o
    ON c.customer_id = o.customer_id

INNER JOIN dbo.order_items oi
    ON o.order_id = oi.order_id

WHERE o.order_date >= ?
  AND o.order_date < DATEADD(DAY, 1, ?)

  AND EXISTS (

      SELECT 1

      FROM dbo.payments p

      WHERE p.order_id = o.order_id
        AND p.payment_status = 'Completed'

  )

GROUP BY

    c.customer_id,

    c.customer_name

ORDER BY Total_Spent DESC;

"""


# --------------------------------------------------
# CUSTOMER ORDER FREQUENCY QUERY
# --------------------------------------------------

frequency_query = """

SELECT

    Total_Orders,

    COUNT(*) AS Number_Of_Customers

FROM (

    SELECT

        o.customer_id,

        COUNT(DISTINCT o.order_id) AS Total_Orders

    FROM dbo.orders o

    WHERE o.order_date >= ?
      AND o.order_date < DATEADD(DAY, 1, ?)

      AND EXISTS (

          SELECT 1

          FROM dbo.payments p

          WHERE p.order_id = o.order_id
            AND p.payment_status = 'Completed'

      )

    GROUP BY o.customer_id

) AS CustomerOrders

GROUP BY Total_Orders

ORDER BY Total_Orders;

"""


# --------------------------------------------------
# MONTHLY CUSTOMER ACTIVITY QUERY
# --------------------------------------------------

monthly_customer_query = """

SELECT

    YEAR(o.order_date) AS Sales_Year,

    MONTH(o.order_date) AS Sales_Month,

    COUNT(DISTINCT o.customer_id) AS Active_Customers

FROM dbo.orders o

WHERE o.order_date >= ?
  AND o.order_date < DATEADD(DAY, 1, ?)

  AND EXISTS (

      SELECT 1

      FROM dbo.payments p

      WHERE p.order_id = o.order_id
        AND p.payment_status = 'Completed'

  )

GROUP BY

    YEAR(o.order_date),

    MONTH(o.order_date)

ORDER BY

    Sales_Year,

    Sales_Month;

"""


# --------------------------------------------------
# FETCH DATABASE DATA
# --------------------------------------------------

try:

    customer_kpi = fetch_data(
        customer_kpi_query,
        date_params
    )

    customer_data = fetch_data(
        customer_query,
        date_params
    )

    frequency_data = fetch_data(
        frequency_query,
        date_params
    )

    monthly_customer = fetch_data(
        monthly_customer_query,
        date_params
    )

except Exception as error:

    st.error(f"Data loading failed: {error}")
    st.stop()


# --------------------------------------------------
# CUSTOMER KPI CARDS
# --------------------------------------------------

st.subheader("Customer Overview")

if not customer_kpi.empty:

    data = customer_kpi.iloc[0]

    total_customers = int(
        data["Total_Customers"] or 0
    )

    active_customers = int(
        data["Customers_With_Completed_Payments"] or 0
    )

    customers_without_completed_payments = (
        total_customers - active_customers
    )

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Customers with Orders",
        f"{total_customers:,}"
    )

    col2.metric(
        "Active Customers",
        f"{active_customers:,}"
    )

    col3.metric(
        "Customers Without Completed Payments",
        f"{customers_without_completed_payments:,}"
    )

else:

    st.info("No customer KPI data available for this period.")


st.divider()


# --------------------------------------------------
# TOP 10 CUSTOMERS
# --------------------------------------------------

st.subheader("Top 10 Customers by Spending")

if not customer_data.empty:

    top_customers = customer_data.head(10)

    fig_top_customers = px.bar(

        top_customers.sort_values("Total_Spent"),

        x="Total_Spent",

        y="customer_name",

        orientation="h",

        text_auto=".2s",

        title="Top Customers by Total Spending"

    )

    fig_top_customers.update_layout(

        xaxis_title="Total Spending (₹)",

        yaxis_title="Customer",

        height=500

    )

    st.plotly_chart(
        fig_top_customers,
        use_container_width=True
    )

else:

    st.info(
        "No customer purchasing data available for this period."
    )


st.divider()


# --------------------------------------------------
# CUSTOMER ORDER FREQUENCY
# --------------------------------------------------

st.subheader("Customer Order Frequency")

if not frequency_data.empty:

    fig_frequency = px.bar(

        frequency_data,

        x="Total_Orders",

        y="Number_Of_Customers",

        text_auto=True,

        title="Number of Completed-Payment Orders per Customer"

    )

    fig_frequency.update_layout(

        xaxis_title="Number of Orders",

        yaxis_title="Number of Customers"

    )

    st.plotly_chart(
        fig_frequency,
        use_container_width=True
    )

else:

    st.info(
        "No customer order frequency data available."
    )


st.divider()


# --------------------------------------------------
# MONTHLY ACTIVE CUSTOMERS
# --------------------------------------------------

st.subheader("Monthly Active Customers")

if not monthly_customer.empty:

    monthly_customer["Month"] = pd.to_datetime(

        monthly_customer["Sales_Year"].astype(str)

        + "-"

        + monthly_customer["Sales_Month"].astype(str)

        + "-01"

    )

    monthly_customer["Month_Label"] = (
        monthly_customer["Month"].dt.strftime("%b %Y")
    )

    fig_monthly = px.line(

        monthly_customer,

        x="Month",

        y="Active_Customers",

        markers=True,

        title="Monthly Customer Activity"

    )

    fig_monthly.update_layout(

        xaxis_title="Month",

        yaxis_title="Active Customers",

        hovermode="x unified"

    )

    st.plotly_chart(
        fig_monthly,
        use_container_width=True
    )

else:

    st.info(
        "No monthly customer activity available."
    )


st.divider()


# --------------------------------------------------
# CUSTOMER PURCHASING DETAILS
# --------------------------------------------------

st.subheader("Customer Purchasing Details")

if not customer_data.empty:

    display_data = customer_data.copy()

    display_data["Total_Spent"] = (
        display_data["Total_Spent"]
        .apply(lambda value: f"₹{value:,.2f}")
    )

    display_data["Average_Order_Value"] = (
        display_data["Average_Order_Value"]
        .apply(lambda value: f"₹{value:,.2f}")
    )

    st.dataframe(

        display_data,

        use_container_width=True,

        hide_index=True

    )

else:

    st.info(
        "No customer records available for this period."
    )


# --------------------------------------------------
# FOOTER
# --------------------------------------------------

st.divider()

st.caption(
    "E-commerce Analytics Platform | Customer Analytics Dashboard"
)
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

        columns = [column[0] for column in cursor.description]
        rows = cursor.fetchall()

        return pd.DataFrame.from_records(rows, columns=columns)

    finally:
        cursor.close()
        conn.close()


# --------------------------------------------------
# DASHBOARD TITLE
# --------------------------------------------------

st.title("💰 Sales & Revenue Dashboard")

st.write(
    "Detailed analysis of sales performance, "
    "revenue trends and payment methods."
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

st.subheader("📅 Filter Sales by Date")

col1, col2 = st.columns(2)

with col1:

    start_date = st.date_input(
        "Start Date",
        value=min_date,
        min_value=min_date,
        max_value=max_date
    )

with col2:

    end_date = st.date_input(
        "End Date",
        value=max_date,
        min_value=min_date,
        max_value=max_date
    )

if start_date > end_date:

    st.error("Start Date cannot be later than End Date.")
    st.stop()

date_params = (start_date, end_date)

st.caption(
    f"Showing sales data from {start_date} to {end_date}"
)

st.divider()


# --------------------------------------------------
# DAILY REVENUE
# --------------------------------------------------

daily_revenue_query = """

SELECT

    CAST(o.order_date AS DATE) AS Sales_Date,

    SUM(
        (oi.quantity * oi.unit_price)
        - COALESCE(oi.discount, 0)
    ) AS Daily_Revenue

FROM dbo.orders o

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

GROUP BY CAST(o.order_date AS DATE)

ORDER BY Sales_Date;

"""


# --------------------------------------------------
# MONTHLY REVENUE
# --------------------------------------------------

monthly_revenue_query = """

SELECT

    YEAR(o.order_date) AS Sales_Year,

    MONTH(o.order_date) AS Sales_Month,

    SUM(
        (oi.quantity * oi.unit_price)
        - COALESCE(oi.discount, 0)
    ) AS Monthly_Revenue

FROM dbo.orders o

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
    YEAR(o.order_date),
    MONTH(o.order_date)

ORDER BY
    Sales_Year,
    Sales_Month;

"""


# --------------------------------------------------
# PAYMENT METHOD ANALYSIS
# --------------------------------------------------

payment_method_query = """

SELECT

    p.payment_method,

    COUNT(*) AS Total_Payments,

    SUM(p.amount) AS Total_Amount

FROM dbo.payments p

INNER JOIN dbo.orders o
    ON p.order_id = o.order_id

WHERE p.payment_status = 'Completed'

  AND o.order_date >= ?
  AND o.order_date < DATEADD(DAY, 1, ?)

GROUP BY p.payment_method

ORDER BY Total_Amount DESC;

"""


# --------------------------------------------------
# PAYMENT STATUS ANALYSIS
# --------------------------------------------------

payment_status_query = """

SELECT

    p.payment_status,

    COUNT(*) AS Total_Payments,

    SUM(p.amount) AS Total_Amount

FROM dbo.payments p

INNER JOIN dbo.orders o
    ON p.order_id = o.order_id

WHERE o.order_date >= ?
  AND o.order_date < DATEADD(DAY, 1, ?)

GROUP BY p.payment_status

ORDER BY Total_Payments DESC;

"""


# --------------------------------------------------
# FETCH FILTERED DATA
# --------------------------------------------------

try:

    daily_revenue = fetch_data(
        daily_revenue_query,
        date_params
    )

    monthly_revenue = fetch_data(
        monthly_revenue_query,
        date_params
    )

    payment_method = fetch_data(
        payment_method_query,
        date_params
    )

    payment_status = fetch_data(
        payment_status_query,
        date_params
    )

except Exception as error:

    st.error(f"Data loading failed: {error}")
    st.stop()


# --------------------------------------------------
# DAILY REVENUE CHART
# --------------------------------------------------

st.subheader("Daily Revenue Trend")

if not daily_revenue.empty:

    daily_revenue["Sales_Date"] = pd.to_datetime(
        daily_revenue["Sales_Date"]
    )

    fig_daily = px.line(
        daily_revenue,
        x="Sales_Date",
        y="Daily_Revenue",
        markers=True,
        title="Daily Sales Revenue"
    )

    fig_daily.update_layout(
        xaxis_title="Date",
        yaxis_title="Revenue (₹)",
        hovermode="x unified"
    )

    st.plotly_chart(
        fig_daily,
        use_container_width=True
    )

else:

    st.info("No daily revenue data available for this period.")


st.divider()


# --------------------------------------------------
# MONTHLY REVENUE CHART
# --------------------------------------------------

st.subheader("Monthly Revenue Analysis")

if not monthly_revenue.empty:

    monthly_revenue["Month"] = pd.to_datetime(
        monthly_revenue["Sales_Year"].astype(str)
        + "-"
        + monthly_revenue["Sales_Month"].astype(str)
        + "-01"
    )

    monthly_revenue["Month_Label"] = (
        monthly_revenue["Month"].dt.strftime("%b %Y")
    )

    fig_monthly = px.bar(
        monthly_revenue,
        x="Month_Label",
        y="Monthly_Revenue",
        text_auto=".2s",
        title="Monthly Revenue"
    )

    fig_monthly.update_layout(
        xaxis_title="Month",
        yaxis_title="Revenue (₹)"
    )

    st.plotly_chart(
        fig_monthly,
        use_container_width=True
    )

else:

    st.info("No monthly revenue data available for this period.")


st.divider()


# --------------------------------------------------
# PAYMENT METHOD ANALYSIS
# --------------------------------------------------

st.subheader("Revenue by Payment Method")

if not payment_method.empty:

    col1, col2 = st.columns(2)

    with col1:

        fig_payment = px.pie(
            payment_method,
            names="payment_method",
            values="Total_Amount",
            hole=0.45,
            title="Payment Method Distribution"
        )

        st.plotly_chart(
            fig_payment,
            use_container_width=True
        )

    with col2:

        st.dataframe(
            payment_method,
            use_container_width=True,
            hide_index=True
        )

else:

    st.info("No payment method data available for this period.")


st.divider()


# --------------------------------------------------
# PAYMENT STATUS ANALYSIS
# --------------------------------------------------

st.subheader("Payment Status Analysis")

if not payment_status.empty:

    fig_status = px.bar(
        payment_status,
        x="payment_status",
        y="Total_Payments",
        color="payment_status",
        text_auto=True,
        title="Payment Count by Status"
    )

    fig_status.update_layout(
        xaxis_title="Payment Status",
        yaxis_title="Number of Payments",
        showlegend=False
    )

    st.plotly_chart(
        fig_status,
        use_container_width=True
    )

    st.dataframe(
        payment_status,
        use_container_width=True,
        hide_index=True
    )

else:

    st.info("No payment status data available for this period.")


# --------------------------------------------------
# FOOTER
# --------------------------------------------------

st.divider()

st.caption(
    "E-commerce Analytics Platform | Sales & Revenue Dashboard"
)
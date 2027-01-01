
import streamlit as st
import pandas as pd
import plotly.express as px

from database.db_connection import get_connection


# --------------------------------------------------
# PAGE CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="Product & Category Dashboard",
    page_icon="📦",
    layout="wide"
)


# --------------------------------------------------
# DATABASE CONNECTION FUNCTION
# --------------------------------------------------

@st.cache_data(ttl=60)
def fetch_data(query):

    conn = get_connection()

    if conn is None:
        raise ConnectionError("SQL Server connection failed.")

    cursor = conn.cursor()

    try:
        cursor.execute(query)

        columns = [column[0] for column in cursor.description]
        rows = cursor.fetchall()

        return pd.DataFrame.from_records(rows, columns=columns)

    finally:
        cursor.close()
        conn.close()


# --------------------------------------------------
# DASHBOARD TITLE
# --------------------------------------------------

st.title("📦 Product & Category Dashboard")

st.write(
    "Analyze product performance, category revenue "
    "and best-selling products."
)

st.divider()


# --------------------------------------------------
# PRODUCT KPI QUERY
# --------------------------------------------------

product_kpi_query = """

SELECT

    COUNT(*) AS Total_Products,

    SUM(
        CASE
            WHEN stock_quantity > 0 THEN 1
            ELSE 0
        END
    ) AS Available_Products

FROM dbo.products;

"""


# --------------------------------------------------
# BEST-SELLING PRODUCTS QUERY
# --------------------------------------------------

best_selling_query = """

SELECT TOP 10

    p.product_name AS Product_Name,

    SUM(oi.quantity) AS Units_Sold,

    SUM(
        (oi.quantity * oi.unit_price)
        - COALESCE(oi.discount, 0)
    ) AS Total_Revenue

FROM dbo.products p

INNER JOIN dbo.order_items oi
    ON p.product_id = oi.product_id

WHERE EXISTS (

    SELECT 1

    FROM dbo.payments pay

    WHERE pay.order_id = oi.order_id
      AND pay.payment_status = 'Completed'

)

GROUP BY p.product_id, p.product_name

ORDER BY Units_Sold DESC;

"""


# --------------------------------------------------
# CATEGORY REVENUE QUERY
# --------------------------------------------------

category_query = """

SELECT

    p.category AS Category,

    SUM(oi.quantity) AS Units_Sold,

    SUM(
        (oi.quantity * oi.unit_price)
        - COALESCE(oi.discount, 0)
    ) AS Total_Revenue

FROM dbo.products p

INNER JOIN dbo.order_items oi
    ON p.product_id = oi.product_id

WHERE EXISTS (

    SELECT 1

    FROM dbo.payments pay

    WHERE pay.order_id = oi.order_id
      AND pay.payment_status = 'Completed'

)

GROUP BY p.category

ORDER BY Total_Revenue DESC;

"""


# --------------------------------------------------
# FETCH DATA
# --------------------------------------------------

try:

    product_kpi = fetch_data(product_kpi_query)

    best_selling = fetch_data(best_selling_query)

    category_data = fetch_data(category_query)

except Exception as error:

    st.error(f"Data loading failed: {error}")
    st.stop()


# --------------------------------------------------
# PRODUCT KPI CARDS
# --------------------------------------------------

if not product_kpi.empty:

    data = product_kpi.iloc[0]

    total_products = int(data["Total_Products"] or 0)

    available_products = int(
        data["Available_Products"] or 0
    )

    unavailable_products = (
        total_products - available_products
    )

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Total Products",
        f"{total_products:,}"
    )

    col2.metric(
        "Available Products",
        f"{available_products:,}"
    )

    col3.metric(
        "Out-of-Stock Products",
        f"{unavailable_products:,}"
    )


st.divider()


# --------------------------------------------------
# BEST-SELLING PRODUCTS
# --------------------------------------------------

st.subheader("Top 10 Best-Selling Products")

if not best_selling.empty:

    fig_products = px.bar(
        best_selling.sort_values("Units_Sold"),
        x="Units_Sold",
        y="Product_Name",
        orientation="h",
        text_auto=True,
        title="Products Ranked by Units Sold"
    )

    fig_products.update_layout(
        xaxis_title="Units Sold",
        yaxis_title="Product",
        height=500
    )

    st.plotly_chart(
        fig_products,
        use_container_width=True
    )

    st.dataframe(
        best_selling,
        use_container_width=True,
        hide_index=True
    )

else:

    st.info("No product sales data available.")


st.divider()


# --------------------------------------------------
# CATEGORY REVENUE ANALYSIS
# --------------------------------------------------

st.subheader("Category-wise Revenue")

if not category_data.empty:

    col1, col2 = st.columns(2)

    with col1:

        fig_category = px.bar(
            category_data,
            x="Category",
            y="Total_Revenue",
            text_auto=".2s",
            title="Revenue by Category"
        )

        fig_category.update_layout(
            xaxis_title="Category",
            yaxis_title="Revenue (₹)"
        )

        st.plotly_chart(
            fig_category,
            use_container_width=True
        )

    with col2:

        fig_distribution = px.pie(
            category_data,
            names="Category",
            values="Total_Revenue",
            hole=0.45,
            title="Category Revenue Distribution"
        )

        st.plotly_chart(
            fig_distribution,
            use_container_width=True
        )


    st.subheader("Category Performance Table")

    st.dataframe(
        category_data,
        use_container_width=True,
        hide_index=True
    )

else:

    st.info("No category data available.")


# --------------------------------------------------
# FOOTER
# --------------------------------------------------

st.divider()

st.caption(
    "E-commerce Analytics Platform | Product & Category Dashboard"
)

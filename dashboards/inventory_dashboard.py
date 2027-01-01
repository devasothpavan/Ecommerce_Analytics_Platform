
import streamlit as st
import pandas as pd
import plotly.express as px

from database.db_connection import get_connection


# --------------------------------------------------
# PAGE CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="Inventory Analytics",
    page_icon="📦",
    layout="wide"
)

st.title("📦 Inventory Analytics Dashboard")
st.write(
    "Monitor stock availability, product inventory "
    "and inventory movements."
)


# --------------------------------------------------
# DATABASE FUNCTION
# --------------------------------------------------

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


# --------------------------------------------------
# 1. INVENTORY KPI DATA
# --------------------------------------------------

kpi_query = """
SELECT
    COUNT(*) AS Total_Products,

    COALESCE(SUM(stock_quantity), 0) AS Total_Stock,

    SUM(
        CASE
            WHEN stock_quantity > 0 THEN 1
            ELSE 0
        END
    ) AS Available_Products,

    SUM(
        CASE
            WHEN stock_quantity = 0 THEN 1
            ELSE 0
        END
    ) AS Out_Of_Stock_Products,

    SUM(
        CASE
            WHEN stock_quantity BETWEEN 1 AND 10 THEN 1
            ELSE 0
        END
    ) AS Low_Stock_Products

FROM dbo.products;
"""


# --------------------------------------------------
# 2. PRODUCT STOCK DETAILS
# --------------------------------------------------

stock_query = """
SELECT
    product_id,
    product_name,
    category,
    stock_quantity

FROM dbo.products

ORDER BY stock_quantity ASC;
"""


# --------------------------------------------------
# 3. INVENTORY MOVEMENT ANALYSIS
# --------------------------------------------------

movement_query = """
SELECT
    transaction_type,
    SUM(quantity_changed) AS Total_Quantity

FROM dbo.inventory

GROUP BY transaction_type

ORDER BY Total_Quantity DESC;
"""


# --------------------------------------------------
# LOAD DATA
# --------------------------------------------------

kpi_data = fetch_data(kpi_query)
stock_data = fetch_data(stock_query)
movement_data = fetch_data(movement_query)


if kpi_data.empty or stock_data.empty:

    st.warning("Inventory data is not available.")

else:

    # --------------------------------------------------
    # KPI CARDS
    # --------------------------------------------------

    kpi = kpi_data.iloc[0]

    col1, col2, col3, col4, col5 = st.columns(5)

    col1.metric(
        "Total Products",
        int(kpi["Total_Products"] or 0)
    )

    col2.metric(
        "Total Stock Units",
        int(kpi["Total_Stock"] or 0)
    )

    col3.metric(
        "Available Products",
        int(kpi["Available_Products"] or 0)
    )

    col4.metric(
        "Out of Stock",
        int(kpi["Out_Of_Stock_Products"] or 0)
    )

    col5.metric(
        "Low Stock",
        int(kpi["Low_Stock_Products"] or 0)
    )


    st.divider()


    # --------------------------------------------------
    # PRODUCT STOCK CHART
    # --------------------------------------------------

    st.subheader("Product-wise Stock Availability")

    stock_chart = px.bar(
        stock_data,
        x="product_name",
        y="stock_quantity",
        color="category",
        title="Current Stock by Product",
        labels={
            "product_name": "Product",
            "stock_quantity": "Stock Quantity",
            "category": "Category"
        }
    )

    st.plotly_chart(
        stock_chart,
        use_container_width=True
    )


    # --------------------------------------------------
    # LOW STOCK PRODUCTS
    # --------------------------------------------------

    st.subheader("⚠️ Low Stock Products")

    low_stock = stock_data[
        (stock_data["stock_quantity"] > 0)
        & (stock_data["stock_quantity"] <= 10)
    ]

    if low_stock.empty:
        st.success("No low-stock products found.")
    else:
        st.dataframe(
            low_stock,
            use_container_width=True,
            hide_index=True
        )


    # --------------------------------------------------
    # OUT OF STOCK PRODUCTS
    # --------------------------------------------------

    st.subheader("Out-of-Stock Products")

    out_of_stock = stock_data[
        stock_data["stock_quantity"] == 0
    ]

    if out_of_stock.empty:
        st.success("No out-of-stock products found.")
    else:
        st.dataframe(
            out_of_stock,
            use_container_width=True,
            hide_index=True
        )


    st.divider()


    # --------------------------------------------------
    # INVENTORY MOVEMENT ANALYSIS
    # --------------------------------------------------

    st.subheader("Inventory Movement Analysis")

    if movement_data.empty:

        st.info("No inventory movement records available.")

    else:

        movement_chart = px.bar(
            movement_data,
            x="transaction_type",
            y="Total_Quantity",
            color="transaction_type",
            title="Quantity by Inventory Transaction Type",
            labels={
                "transaction_type": "Transaction Type",
                "Total_Quantity": "Total Quantity"
            }
        )

        st.plotly_chart(
            movement_chart,
            use_container_width=True
        )

        st.dataframe(
            movement_data,
            use_container_width=True,
            hide_index=True
        )


# --------------------------------------------------
# FOOTER
# --------------------------------------------------

st.divider()

st.caption(
    "E-commerce Analytics Platform | Inventory Analytics"
)

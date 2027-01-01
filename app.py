import streamlit as st

st.set_page_config(
    page_title="E-commerce Analytics Platform",
    page_icon="📊",
    layout="wide"
)

st.title("📊 E-commerce Analytics Platform")
st.markdown("### Business Intelligence and Analytics Dashboard")
st.divider()

# Dashboard navigation
dashboard = st.sidebar.radio(
    "Select Dashboard",
    [
        "Executive Dashboard",
        "Sales Dashboard",
        "Product Dashboard",
        "Customer Dashboard",
        "Inventory Dashboard",
        "Operations Dashboard"
    ]
)

# Dashboard selection
if dashboard == "Executive Dashboard":
    from dashboards import executive_dashboard

elif dashboard == "Sales Dashboard":
    from dashboards import sales_dashboard

elif dashboard == "Product Dashboard":
    from dashboards import product_dashboard

elif dashboard == "Customer Dashboard":
    from dashboards import customer_dashboard

elif dashboard == "Inventory Dashboard":
    from dashboards import inventory_dashboard

elif dashboard == "Operations Dashboard":
    from dashboards import operations_dashboard
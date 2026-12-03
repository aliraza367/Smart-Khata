import streamlit as st
import data_handler as db
import inventory
import khata
import sales

db.setup_files()
st.set_page_config(page_title="Smart Khata", page_icon="🏪", layout="wide")


def show_result(result):
    success, message = result
    if success:
        st.success(message)
    else:
        st.error(message)


def products_to_table(products):
    """Convert product list to a nicer table for display."""
    table = []
    for p in products:
        table.append({"ID": p["id"], "Name": p["name"], "Category": p["category"],
                      "Price": p["price"], "Quantity": p["quantity"],
                      "Min Stock": p["min_stock"]})
    return table


# ---------------- PAGES ----------------

def dashboard_page():
    st.title("🏪 Smart Inventory & Khata")
    products = inventory.get_products()
    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Total Products", len(products))
    col2.metric("Stock Value", "Rs " + str(inventory.total_stock_value()))
    col3.metric("Today's Sales", "Rs " + str(sales.sales_today()))
    col4.metric("Total Udhaar Pending", "Rs " + str(khata.total_udhaar()))

    st.subheader("⚠️ Low Stock Alert")
    low = inventory.low_stock_products()
    if not products:
        st.info("No products added yet. Add products to track low stock.")
    elif len(low) == 0:
        st.success("All products have enough stock.")
    else:
        st.table(products_to_table(low))


def products_page():
    st.title("📦 Products")
    tab1, tab2, tab3 = st.tabs(["View / Search", "Add Product", "Edit / Delete"])

    with tab1:
        keyword = st.text_input("Search by name or category")
        sort_field = st.selectbox("Sort by", ["name", "price", "quantity"])
        descending = st.checkbox("Descending order")
        if keyword:
            products = inventory.search_products(keyword)
        else:
            products = inventory.get_products()
        products = inventory.sort_products(products, sort_field, descending)
        if len(products) == 0:
            st.info("No products found.")
        else:
            st.dataframe(products_to_table(products), width='stretch')

    with tab2:
        with st.form("add_product_form", clear_on_submit=True):
            name = st.text_input("Product name")
            category = st.text_input("Category", value="General")
            price = st.number_input("Price (Rs)", min_value=0.0, step=1.0)
            quantity = st.number_input("Opening quantity", min_value=0, step=1)
            min_stock = st.number_input("Low stock alert level", min_value=0, step=1, value=5)
            if st.form_submit_button("Add Product"):
                show_result(inventory.add_product(name, category, price, int(quantity), int(min_stock)))

    with tab3:
        products = inventory.get_products()
        if len(products) == 0:
            st.info("No products yet.")
        else:
            labels = {}
            for p in products:
                labels[p["name"] + " (ID " + str(p["id"]) + ")"] = p
            choice = st.selectbox("Select product", list(labels.keys()))
            p = labels[choice]
            new_name = st.text_input("Name", value=p["name"], key="edit_name")
            new_cat = st.text_input("Category", value=p["category"], key="edit_cat")
            new_price = st.number_input("Price", value=p["price"], min_value=0.0, key="edit_price")
            new_min = st.number_input("Low stock level", value=p["min_stock"], min_value=0, key="edit_min")
            col1, col2 = st.columns(2)
            if col1.button("Update"):
                show_result(inventory.update_product(p["id"], new_name, new_cat, new_price, int(new_min)))
            if col2.button("Delete"):
                show_result(inventory.delete_product(p["id"]))


def stock_page():
    st.title("📥 Stock In")
    products = inventory.get_products()
    if len(products) == 0:
        st.info("Add products first.")
        return
    labels = {}
    for p in products:
        labels[p["name"] + " (In stock: " + str(p["quantity"]) + ")"] = p["id"]
    choice = st.selectbox("Product", list(labels.keys()))
    qty = st.number_input("Quantity received", min_value=1, step=1)
    if st.button("Add Stock"):
        show_result(inventory.stock_in(labels[choice], int(qty)))


def sale_page():
    st.title("🧾 New Sale")
    products = inventory.get_products()
    if len(products) == 0:
        st.info("Add products first.")
        return
    labels = {}
    for p in products:
        labels[p["name"] + " - Rs " + str(p["price"]) + " (Stock: " + str(p["quantity"]) + ")"] = p
    choice = st.selectbox("Product", list(labels.keys()))
    product = labels[choice]
    qty = st.number_input("Quantity", min_value=1, step=1)
    st.write("**Bill total: Rs " + str(product["price"] * qty) + "**")
    payment_type = st.radio("Payment type", ["Cash", "Udhaar"], horizontal=True)

    customer_id = None
    if payment_type == "Udhaar":
        customers = khata.get_customers()
        if len(customers) == 0:
            st.warning("No customers yet. Add one in the Khata page.")
        else:
            cust_labels = {}
            for c in customers:
                cust_labels[c["name"] + " (Balance: Rs " + str(c["balance"]) + ")"] = c["id"]
            customer_id = cust_labels[st.selectbox("Customer", list(cust_labels.keys()))]

    if st.button("Complete Sale"):
        show_result(sales.make_sale(product["id"], int(qty), payment_type, customer_id))


def khata_page():
    st.title("📒 Customer Khata")
    tab1, tab2, tab3 = st.tabs(["Customers", "Add Customer", "Udhaar / Payment"])

    with tab1:
        customers = khata.get_customers()
        if len(customers) == 0:
            st.info("No customers yet.")
        else:
            table = []
            for c in customers:
                table.append({"ID": c["id"], "Name": c["name"], "Phone": c["phone"],
                              "Balance (Rs)": c["balance"]})
            st.dataframe(table, width='stretch')
            st.write("**Total pending udhaar: Rs " + str(khata.total_udhaar()) + "**")

            labels = {}
            for c in customers:
                labels[c["name"]] = c["id"]
            who = st.selectbox("View ledger of", list(labels.keys()))
            ledger = khata.get_ledger(labels[who])
            if len(ledger) == 0:
                st.info("No entries yet.")
            else:
                st.dataframe(ledger, width='stretch')

    with tab2:
        with st.form("add_customer_form", clear_on_submit=True):
            name = st.text_input("Customer name")
            phone = st.text_input("Phone (digits only)")
            if st.form_submit_button("Add Customer"):
                show_result(khata.add_customer(name, phone))

    with tab3:
        customers = khata.get_customers()
        if len(customers) == 0:
            st.info("Add a customer first.")
        else:
            labels = {}
            for c in customers:
                labels[c["name"] + " (Balance: Rs " + str(c["balance"]) + ")"] = c["id"]
            choice = st.selectbox("Customer", list(labels.keys()), key="khata_customer")
            amount = st.number_input("Amount (Rs)", min_value=0.0, step=10.0)
            note = st.text_input("Note (optional)")
            col1, col2 = st.columns(2)
            if col1.button("Give Udhaar"):
                show_result(khata.give_udhaar(labels[choice], amount, note))
            if col2.button("Receive Payment"):
                show_result(khata.receive_payment(labels[choice], amount, note))


def reports_page():
    st.title("📊 Reports")
    st.subheader("Sales by date")
    by_date = sales.sales_by_date()
    if len(by_date) == 0:
        st.info("No sales yet.")
    else:
        st.bar_chart(by_date)

    st.subheader("Top selling products")
    top = sales.top_products()
    if len(top) == 0:
        st.info("No sales yet.")
    else:
        table = []
        for name, qty in top:
            table.append({"Product": name, "Units sold": qty})
        st.table(table)

    st.subheader("All sales")
    st.dataframe(sales.get_sales(), width='stretch')


# ---------------- MENU ----------------

menu = st.sidebar.radio("Menu", ["Dashboard", "Products", "Stock In", "New Sale",
                                 "Khata", "Reports"])
if menu == "Dashboard":
    dashboard_page()
elif menu == "Products":
    products_page()
elif menu == "Stock In":
    stock_page()
elif menu == "New Sale":
    sale_page()
elif menu == "Khata":
    khata_page()
else:
    reports_page()

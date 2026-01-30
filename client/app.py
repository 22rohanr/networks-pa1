import streamlit as st
import requests

ORDERING_BASE = "http://localhost:5000"  # if same VM; else use http://<VM_IP>:5000

st.set_page_config(page_title="PA1 Client", layout="centered")

st.title("PA1 Client")

tab1, tab2 = st.tabs(["Grocery Order", "Restock Order"])

with tab1:
    st.header("Grocery Order")
    customer_id = st.text_input("Customer ID", placeholder="e.g. c123")

    st.subheader("Items")
    item1 = st.text_input("Item 1 name", placeholder="apples", key="g1")
    qty1 = st.number_input("Item 1 quantity", min_value=0, step=1, key="gq1")

    item2 = st.text_input("Item 2 name", placeholder="milk", key="g2")
    qty2 = st.number_input("Item 2 quantity", min_value=0, step=1, key="gq2")

    if st.button("Submit Grocery Order"):
        payload = {
            "customer_id": customer_id,
            "items": [
                {"name": item1, "quantity": qty1},
                {"name": item2, "quantity": qty2},
            ],
        }
        r = requests.post(f"{ORDERING_BASE}/order/grocery", json=payload, timeout=10)
        st.write("Status:", r.status_code)
        st.json(r.json())

with tab2:
    st.header("Restock Order")
    supplier_id = st.text_input("Supplier ID", placeholder="e.g. s999")

    st.subheader("Items")
    item1 = st.text_input("Item 1 name", placeholder="beans", key="r1")
    qty1 = st.number_input("Item 1 quantity", min_value=0, step=1, key="rq1")

    item2 = st.text_input("Item 2 name", placeholder="rice", key="r2")
    qty2 = st.number_input("Item 2 quantity", min_value=0, step=1, key="rq2")

    if st.button("Submit Restock Order"):
        payload = {
            "supplier_id": supplier_id,
            "items": [
                {"name": item1, "quantity": qty1},
                {"name": item2, "quantity": qty2},
            ],
        }
        r = requests.post(f"{ORDERING_BASE}/order/restock", json=payload, timeout=10)
        st.write("Status:", r.status_code)
        st.json(r.json())

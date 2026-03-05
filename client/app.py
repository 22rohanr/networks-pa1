import streamlit as st
import requests

# ORDERING_BASE = "http://localhost:5000"
ORDERING_BASE = "http://localhost:5001"

st.title("Team 3 UI")

mode = st.radio("Mode", ["Grocery", "Restock"], horizontal=True)

def build_items(max_items: int = 5):
    st.subheader("Items (up to 5)")
    items = []
    for i in range(max_items):
        c1, c2 = st.columns([3, 1])
        name = c1.text_input(f"Item {i+1} name", key=f"name_{mode}_{i}").strip()
        qty = c2.number_input(
            f"Qty {i+1}", min_value=1, max_value=999, value=1, step=1, key=f"qty_{mode}_{i}"
        )
        if name:
            items.append({"name": name, "quantity": int(qty)})
    return items

if mode == "Grocery":
    customer_id = st.text_input("Customer ID", value="c1").strip()
    items = build_items(5)

    if st.button("Place Grocery Order"):
        if not customer_id:
            st.error("Customer ID is required.")
        elif len(items) == 0:
            st.error("Please enter at least one item.")
        else:
            payload = {"customer_id": customer_id, "items": items}
            try:
                r = requests.post(f"{ORDERING_BASE}/order/grocery", json=payload, timeout=30)
                st.json(r.json())
            except requests.exceptions.RequestException as e:
                st.error(f"Request failed: {e}")

else:
    supplier_id = st.text_input("Supplier ID", value="s1").strip()
    items = build_items(5)

    if st.button("Place Restock Order"):
        if not supplier_id:
            st.error("Supplier ID is required.")
        elif len(items) == 0:
            st.error("Please enter at least one item.")
        else:
            payload = {"supplier_id": supplier_id, "items": items}
            try:
                r = requests.post(f"{ORDERING_BASE}/order/restock", json=payload, timeout=30)
                st.json(r.json())
            except requests.exceptions.RequestException as e:
                st.error(f"Request failed: {e}")

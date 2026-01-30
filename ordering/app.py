from flask import Flask, request, jsonify
import grpc

import grocery_pb2
import grocery_pb2_grpc

INVENTORY_ADDR = "localhost:50051"  # if on same VM; change if on different host

app = Flask(__name__)

def build_items(items_json):
    items = []
    for it in items_json:
        name = str(it.get("name", "")).strip()
        qty = int(it.get("quantity", 0))
        if name and qty > 0:
            items.append(grocery_pb2.Item(name=name, quantity=qty))
    return items

def call_inventory(order_request: grocery_pb2.OrderRequest):
    with grpc.insecure_channel(INVENTORY_ADDR) as channel:
        stub = grocery_pb2_grpc.InventoryServiceStub(channel)
        return stub.SubmitOrder(order_request)

@app.post("/order/grocery")
def grocery_order():
    data = request.get_json(force=True, silent=True) or {}
    customer_id = str(data.get("customer_id", "")).strip()
    items = build_items(data.get("items", []))

    if not customer_id or len(items) == 0:
        return jsonify({"ok": False, "error": "customer_id and at least 1 valid item required"}), 400

    req = grocery_pb2.OrderRequest(
        grocery=grocery_pb2.GroceryOrder(customer_id=customer_id, items=items)
    )
    reply = call_inventory(req)
    return jsonify({"ok": reply.status == grocery_pb2.OK, "status": int(reply.status), "message": reply.message})

@app.post("/order/restock")
def restock_order():
    data = request.get_json(force=True, silent=True) or {}
    supplier_id = str(data.get("supplier_id", "")).strip()
    items = build_items(data.get("items", []))

    if not supplier_id or len(items) == 0:
        return jsonify({"ok": False, "error": "supplier_id and at least 1 valid item required"}), 400

    req = grocery_pb2.OrderRequest(
        restock=grocery_pb2.RestockOrder(supplier_id=supplier_id, items=items)
    )
    reply = call_inventory(req)
    return jsonify({"ok": reply.status == grocery_pb2.OK, "status": int(reply.status), "message": reply.message})

@app.get("/health")
def health():
    return jsonify({"ok": True})

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)

from flask import Flask, request, jsonify
import os
import grpc
import time
import grocery_pb2
import grocery_pb2_grpc

INVENTORY_ADDR = os.environ.get("INVENTORY_GRPC_ADDR", "inventory-external:50051")
# INVENTORY_ADDR = "172.16.6.67:50051"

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
    t0 = time.time()
    with grpc.insecure_channel(INVENTORY_ADDR) as channel:
        stub = grocery_pb2_grpc.InventoryServiceStub(channel)
        resp = stub.SubmitOrder(order_request)
    ms = int((time.time() - t0) * 1000)
    print(f"[Ordering] latency_ms={ms} status={int(resp.status)} msg={resp.message}")
    return resp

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
    
    return jsonify({"ok": reply.status == grocery_pb2.OK, "status": int(reply.status), "total_price": reply.total_price, "message": reply.message})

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
    # app.run(host="0.0.0.0", port=5000, debug=True)
    port = int(os.environ.get("PORT", "5001"))
    app.run(host="0.0.0.0", port=port, debug=True)

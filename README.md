# Networks PA1

This project implements Milestone 1 of PA1 using a simple three-service architecture:

- **Client (Streamlit)** — browser-based UI for submitting orders  
- **Ordering Service (Flask + HTTP/JSON)** — receives client requests and forwards them internally  
- **Inventory Service (gRPC + Protobuf)** — internal service that processes orders (stub behavior for Milestone 1)

The client communicates with Ordering over HTTP + JSON, and Ordering communicates with Inventory using gRPC + Protobuf.

---

## Python environment

Activate the Python environment:

```bash
source ~/.venv/bin/activate
```

---

## PA1

### Run the services

1) Enter the PA directory:

```bash
cd ~/pa1
```

Create 3 terminals, one for each service below:

2) Start Inventory server (gRPC):

```bash
python3 -m inventory.server
```

3) Start Ordering API (Flask):

```bash
python -m ordering.app
```

4) Start Frontend (Streamlit):

```bash
streamlit run client/app.py --server.address 0.0.0.0 --server.port 8501
```

Open the frontend in your browser:
- Local VM: `http://localhost:8501`
- Remote VM: `http://<VM_PUBLIC_IP>:8501` (ensure port 8501 is allowed)

---

## Service overview

### Client - Streamlit
The client is a simple web UI built with Streamlit. It allows users to submit:
- Grocery orders
- Restock orders

When a user submits a form, the client sends an HTTP `POST` request with a JSON payload to the Ordering service.

---

### Ordering Service - Flask HTTP API
The Ordering service acts as the system’s entry point and protocol translator.

It exposes the following endpoints:
- `POST /order/grocery` — submit a grocery order
- `POST /order/restock` — submit a restock order
- `GET /health` — basic health check

Ordering:
1. Receives JSON over HTTP from the client
2. Validates required fields (ID and at least one item)
3. Converts the request into a Protobuf message
4. Calls the Inventory service via gRPC
5. Returns the Inventory response back to the client as JSON

---

### Inventory Service - gRPC + Protobuf
The Inventory service runs a gRPC server (default port `50051`) and implements the method:

```
InventoryService.SubmitOrder(OrderRequest) -> OrderReply
```

For Milestone 1, Inventory performs minimal validation and always responds with success (stub behavior). No persistent storage or database is used at this stage.

---

## Protobuf and gRPC

- The Protobuf schema is defined in `protos/grocery.proto`
- Python gRPC code is generated from the schema into:
  - `grocery_pb2.py`
  - `grocery_pb2_grpc.py`

These generated files define the shared message formats and service interfaces used by both Ordering and Inventory.

---

## Notes

- All services can run on a single VM for Milestone 1.
- Inventory state is not persisted (in-memory only / stubbed).
- Later milestones can extend Inventory to maintain state and communicate with additional services.

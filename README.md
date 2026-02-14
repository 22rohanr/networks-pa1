# Networks PA1

This project is the codebase for Team 3's submission of Programming Assignment 1 in Dr. Gokhale's Computer Networks Class

---
## Our VM Layout

### VM1 – Client and Ordering
**Services**
- Streamlit UI
- Flask Ordering service

**Ports**
- 5000 (Ordering)
- 8501 (Streamlit)

**What it does**
- Receives HTTP JSON requests from the browser
- Calls Inventory via gRPC
- Returns the final response to the client

### VM2 – Inventory
**Services**
- Inventory gRPC server

**Ports**
- 50051 (gRPC)
- 5555 (ZeroMQ PUB to Robots)
- 5556 (ZeroMQ PUB to Analytics)

**What it does**
- Maintains stock
- Publishes robot work to ZeroMQ
- Waits for all 5 robot responses
- Calls Pricing via gRPC
- Publishes analytics events to ZeroMQ

### VM3 – Robots
**Services**
- Five robot processes: produce, dairy, bakery, meat, pantry

**What it does**
- Subscribes to Inventory ZeroMQ on 5555
- Simulates work per unique item
- Reports completion back to Inventory via gRPC

### VM4 – Pricing and Analytics
**Services**
- Pricing gRPC server
- Analytics ZeroMQ subscriber

**Ports**
- 50052 (Pricing gRPC)

**What it does**
- Pricing computes the total bill for fulfilled items
- Analytics logs request_id, order_type, outcome, latency_ms
- Writes logs to `analytics/results.csv`

---

## How to Run the Code

Start services in the following order.

---

### 1. VM4 – Pricing and Analytics

Open **two terminals**.

#### Terminal A (Pricing Service)

```bash
cd ~/networks-pa1
./scripts/gen_proto.sh
python pricing/server.py
```

#### Terminal B (Analytics Service)

```bash
cd ~/networks-pa1
python analytics/server.py
```

---

### 2. VM2 – Inventory

```bash
cd ~/networks-pa1
./scripts/gen_proto.sh
python inventory/server.py
```

You should see:
- Inventory running on port 50051  
- ZeroMQ publishing on ports 5555 and 5556  

---

### 3. VM3 – Robots

```bash
cd ~/networks-pa1
./scripts/gen_proto.sh
chmod +x robots/run_all.sh
./robots/run_all.sh
```

You should see five robots subscribing to port 5555.

---

### 4. VM1 – Ordering and Client

Open **two terminals**.

#### Terminal A (Ordering Service)

```bash
cd ~/networks-pa1
./scripts/gen_proto.sh
python ordering/app.py
```

#### Terminal B (Streamlit Client)

```bash
cd ~/networks-pa1
streamlit run client/app.py --server.port 8501 --server.address 0.0.0.0
```

Open the Streamlit URL in a browser to place orders.

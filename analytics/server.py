import sys
import csv
import os
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))

import zmq

from flatbuffers_gen.groceryfb.FBInvToAnalytics import FBInvToAnalytics

# ZMQ_SUB_ADDR = "tcp://172.16.6.67:5556"

ZMQ_SUB_ADDR = os.environ.get("INVENTORY_ANALYTICS_ZMQ_ADDR", "tcp://inventory:5556")

OUT = Path("analytics/results.csv")

def main():
    ctx = zmq.Context.instance()
    sock = ctx.socket(zmq.SUB)
    sock.connect(ZMQ_SUB_ADDR)
    sock.setsockopt_string(zmq.SUBSCRIBE, "ANALYTICS")

    OUT.parent.mkdir(parents=True, exist_ok=True)
    new = not OUT.exists()

    with OUT.open("a", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["request_id","order_type","outcome","latency_ms"])
        if new:
            w.writeheader()

        print(f"[Analytics] SUB {ZMQ_SUB_ADDR} -> {OUT}")
        while True:
            topic, payload = sock.recv_multipart()
            msg = FBInvToAnalytics.GetRootAs(payload, 0)
            row = {
                "request_id": msg.RequestId().decode(),
                "order_type": int(msg.OrderType()),
                "outcome": int(msg.Outcome()),
                "latency_ms": int(msg.LatencyMs()),
            }
            w.writerow(row)
            f.flush()
            print("[Analytics]", row)

if __name__ == "__main__":
    main()

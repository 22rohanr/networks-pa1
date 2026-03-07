from concurrent import futures
import os
import sys
import time
import uuid
import grpc

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import grocery_pb2
import grocery_pb2_grpc

from inventory.aisles import aisle_for_item
from inventory.robot_waiter import RobotWaiter
from inventory.zmq_pub import ZmqPublisher
from inventory.pricing_client import PricingClient
from inventory.fb_builders import build_inv_to_robot, build_inv_to_analytics

FB_FETCH = 0
FB_RESTOCK = 1

OUT_OK = 0
OUT_BAD_REQUEST = 1
OUT_OUT_OF_STOCK = 2
OUT_INTERNAL = 3

class InventoryService(grocery_pb2_grpc.InventoryServiceServicer):
    def __init__(self, pricing_addr: str):
        self.waiter = RobotWaiter(expected_robots=5)

        self.robots_pub = ZmqPublisher("tcp://0.0.0.0:5555")
        self.analytics_pub = ZmqPublisher("tcp://0.0.0.0:5556")

        self.pricing = PricingClient(pricing_addr)

        self.stock = {
            "apple": 20, "banana": 20, "milk": 10, "bread": 15,
            "eggs": 30, "chicken": 8, "rice": 25, "pasta": 25,
        }

    def SubmitOrder(self, request, context):
        start = time.time()
        request_id = str(uuid.uuid4())

        if request.HasField("grocery"):
            order_type_fb = FB_FETCH
            customer_id = request.grocery.customer_id.strip()
            supplier_id = ""
            items = list(request.grocery.items)
            if (not customer_id) or len(items) == 0:
                self._publish_analytics(request_id, order_type_fb, OUT_BAD_REQUEST, start)
                return grocery_pb2.OrderReply(status=grocery_pb2.BAD_REQUEST, message="Missing customer_id or items")
        elif request.HasField("restock"):
            order_type_fb = FB_RESTOCK
            supplier_id = request.restock.supplier_id.strip()
            customer_id = ""
            items = list(request.restock.items)
            if (not supplier_id) or len(items) == 0:
                self._publish_analytics(request_id, order_type_fb, OUT_BAD_REQUEST, start)
                return grocery_pb2.OrderReply(status=grocery_pb2.BAD_REQUEST, message="Missing supplier_id or items")
        else:
            self._publish_analytics(request_id, FB_FETCH, OUT_BAD_REQUEST, start)
            return grocery_pb2.OrderReply(status=grocery_pb2.BAD_REQUEST, message="No order provided")

        by_aisle = {}
        for it in items:
            by_aisle.setdefault(aisle_for_item(it.name), []).append(it)

        self.waiter.init_request(request_id)

        for aisle, aisle_items in by_aisle.items():
            payload = build_inv_to_robot(request_id, order_type_fb, customer_id, supplier_id, aisle, aisle_items)
            self.robots_pub.send("ORDER", payload)

        ping = build_inv_to_robot(request_id, order_type_fb, customer_id, supplier_id, "PING", [])
        self.robots_pub.send("ORDER", ping)

        ROBOT_WAIT_TIMEOUT = float(os.getenv("ROBOT_WAIT_TIMEOUT", "15.0"))

        if not self.waiter.wait_all(request_id, timeout_s=ROBOT_WAIT_TIMEOUT):
            self.waiter.cleanup(request_id)
            self._publish_analytics(request_id, order_type_fb, OUT_INTERNAL, start)
            return grocery_pb2.OrderReply(status=grocery_pb2.INTERNAL_ERROR, message="Timed out waiting for robots")

        if order_type_fb == FB_FETCH:
            fulfilled = []
            for it in items:
                name = it.name.strip().lower()
                want = int(it.quantity)
                have = int(self.stock.get(name, 0))
                take = min(want, have)
                if take > 0:
                    self.stock[name] = have - take
                    fulfilled.append(grocery_pb2.Item(name=it.name, quantity=take))

            if len(fulfilled) == 0:
                self.waiter.cleanup(request_id)
                self._publish_analytics(request_id, order_type_fb, OUT_OUT_OF_STOCK, start)
                return grocery_pb2.OrderReply(status=grocery_pb2.OUT_OF_STOCK, message="Out of stock")

            bill = self.pricing.get_bill(fulfilled)
            total = bill.total_price if bill.status == grocery_pb2.OK else 0.0

            self.waiter.cleanup(request_id)
            self._publish_analytics(request_id, order_type_fb, OUT_OK, start)
            return grocery_pb2.OrderReply(
                status=grocery_pb2.OK,
                message="Order fulfilled",
                fulfilled=fulfilled,
                total_price=total
            )

        else:
            for it in items:
                name = it.name.strip().lower()
                add = int(it.quantity)
                if add > 0:
                    self.stock[name] = int(self.stock.get(name, 0)) + add

            self.waiter.cleanup(request_id)
            self._publish_analytics(request_id, order_type_fb, OUT_OK, start)
            return grocery_pb2.OrderReply(status=grocery_pb2.OK, message="Restock applied")

    def RobotReport(self, request, context):
        if not request.request_id or not request.robot_id:
            return grocery_pb2.RobotAck(status=grocery_pb2.BAD_REQUEST, message="Missing request_id/robot_id")
        self.waiter.mark_received(request.request_id, request.robot_id)
        return grocery_pb2.RobotAck(status=grocery_pb2.OK, message="Ack")

    def _publish_analytics(self, request_id: str, order_type_fb: int, outcome: int, start_time: float):
        latency_ms = int((time.time() - start_time) * 1000)
        payload = build_inv_to_analytics(request_id, order_type_fb, outcome, latency_ms)
        self.analytics_pub.send("ANALYTICS", payload)

def serve():
    # PRICING_ADDR = "172.16.6.107:50052"
    PRICING_ADDR = os.environ.get("PRICING_GRPC_ADDR", "pricing:50052")
    server = grpc.server(futures.ThreadPoolExecutor(max_workers=20))
    grocery_pb2_grpc.add_InventoryServiceServicer_to_server(InventoryService(PRICING_ADDR), server)
    server.add_insecure_port("0.0.0.0:50051")
    server.start()
    print("Inventory gRPC on 0.0.0.0:50051")
    print("Robots PUB tcp://0.0.0.0:5555")
    print("Analytics PUB tcp://0.0.0.0:5556")
    server.wait_for_termination()

if __name__ == "__main__":
    serve()

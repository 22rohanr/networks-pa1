import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))

from concurrent import futures
import grpc

import grocery_pb2
import grocery_pb2_grpc

PRICES = {
    "apple": 1.25,
    "banana": 0.75,
    "milk": 3.50,
    "bread": 2.99,
    "eggs": 0.30,
    "egg": 0.30,
    "chicken": 6.99,
    "rice": 1.99,
    "pasta": 1.49,
}

def norm(name: str) -> str:
    return name.strip().lower()

class PricingService(grocery_pb2_grpc.PricingServiceServicer):
    def GetBill(self, request, context):
        total = 0.0
        for it in request.items:
            qty = int(it.quantity)
            if qty <= 0:
                continue
            price = PRICES.get(norm(it.name), 2.00)
            total += price * qty
        return grocery_pb2.BillReply(
            status=grocery_pb2.OK,
            message="Bill computed",
            total_price=total
        )

def serve():
    server = grpc.server(futures.ThreadPoolExecutor(max_workers=10))
    grocery_pb2_grpc.add_PricingServiceServicer_to_server(PricingService(), server)
    server.add_insecure_port("0.0.0.0:50052")
    server.start()
    print("Pricing running on 0.0.0.0:50052")
    server.wait_for_termination()

if __name__ == "__main__":
    serve()

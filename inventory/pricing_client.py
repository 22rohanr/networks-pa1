import grpc
import grocery_pb2
import grocery_pb2_grpc

class PricingClient:
    def __init__(self, addr: str):
        self.addr = addr

    def get_bill(self, items):
        with grpc.insecure_channel(self.addr) as channel:
            stub = grocery_pb2_grpc.PricingServiceStub(channel)
            return stub.GetBill(grocery_pb2.BillRequest(items=items))

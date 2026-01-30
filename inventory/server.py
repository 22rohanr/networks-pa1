from concurrent import futures
import grpc

import grocery_pb2
import grocery_pb2_grpc


class InventoryService(grocery_pb2_grpc.InventoryServiceServicer):
    def SubmitOrder(self, request, context):
        # Minimal validation (Milestone 1: just reply success)
        if request.HasField("grocery"):
            if not request.grocery.customer_id or len(request.grocery.items) == 0:
                return grocery_pb2.OrderReply(
                    status=grocery_pb2.BAD_REQUEST,
                    message="Missing customer_id or items"
                )
            return grocery_pb2.OrderReply(status=grocery_pb2.OK, message="Grocery order accepted")

        if request.HasField("restock"):
            if not request.restock.supplier_id or len(request.restock.items) == 0:
                return grocery_pb2.OrderReply(
                    status=grocery_pb2.BAD_REQUEST,
                    message="Missing supplier_id or items"
                )
            return grocery_pb2.OrderReply(status=grocery_pb2.OK, message="Restock order accepted")

        return grocery_pb2.OrderReply(status=grocery_pb2.BAD_REQUEST, message="No order provided")


def serve():
    server = grpc.server(futures.ThreadPoolExecutor(max_workers=10))
    grocery_pb2_grpc.add_InventoryServiceServicer_to_server(InventoryService(), server)
    server.add_insecure_port("0.0.0.0:50051")
    server.start()
    print("Inventory gRPC server running on 0.0.0.0:50051")
    server.wait_for_termination()


if __name__ == "__main__":
    serve()

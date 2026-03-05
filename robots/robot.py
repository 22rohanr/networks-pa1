import time
import zmq
import grpc
import os
import grocery_pb2
import grocery_pb2_grpc

from flatbuffers_gen.groceryfb.FBInvToRobots import FBInvToRobots

# INVENTORY_ADDR = "172.16.6.67:50051"
# ZMQ_SUB_ADDR   = "tcp://172.16.6.67:5555"

INVENTORY_ADDR = os.environ.get("INVENTORY_GRPC_ADDR", "inventory-external:50051")
ZMQ_SUB_ADDR = os.environ.get("INVENTORY_ZMQ_ADDR", "tcp://inventory-external:5555")

SLEEP_PER_UNIQUE_ITEM = 0.15
SLEEP_DUMP = 0.25

def report(request_id, robot_id, aisle, customer_id, supplier_id, handled_items):
    with grpc.insecure_channel(INVENTORY_ADDR) as channel:
        stub = grocery_pb2_grpc.InventoryServiceStub(channel)
        msg = grocery_pb2.RobotResult(
            request_id=request_id,
            robot_id=robot_id,
            aisle=aisle,
            status=grocery_pb2.OK,
            customer_id=customer_id,
            supplier_id=supplier_id,
            handled=[grocery_pb2.Item(name=n, quantity=q) for (n, q) in handled_items],
        )
        return stub.RobotReport(msg)

def main(robot_id: str, my_aisle: str):
    ctx = zmq.Context.instance()
    sock = ctx.socket(zmq.SUB)
    sock.connect(ZMQ_SUB_ADDR)
    sock.setsockopt_string(zmq.SUBSCRIBE, "ORDER")

    print(f"[{robot_id}] aisle={my_aisle} SUB {ZMQ_SUB_ADDR}")

    seen = set()

    while True:
        topic, payload = sock.recv_multipart()
        msg = FBInvToRobots.GetRootAs(payload, 0)

        request_id = msg.RequestId().decode()
        if request_id in seen:
            continue

        aisle = msg.Aisle().decode()
        customer_id = msg.CustomerId().decode() if msg.CustomerId() else ""
        supplier_id = msg.SupplierId().decode() if msg.SupplierId() else ""

        handled = []
        if aisle == my_aisle:
            items = []
            for i in range(msg.ItemsLength()):
                it = msg.Items(i)
                items.append((it.Name().decode(), int(it.Quantity())))

            unique = {n.strip().lower() for (n, _) in items}
            time.sleep(len(unique) * SLEEP_PER_UNIQUE_ITEM)
            time.sleep(SLEEP_DUMP)
            handled = items

        report(request_id, robot_id, my_aisle, customer_id, supplier_id, handled)
        seen.add(request_id)
        print(f"[{robot_id}] reported request={request_id} handled={handled}")

if __name__ == "__main__":
    import sys
    main(sys.argv[1], sys.argv[2])

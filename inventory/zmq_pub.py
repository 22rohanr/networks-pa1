import zmq

class ZmqPublisher:
    def __init__(self, bind_addr: str):
        ctx = zmq.Context.instance()
        self.sock = ctx.socket(zmq.PUB)
        self.sock.bind(bind_addr)

    def send(self, topic: str, payload: bytes):
        self.sock.send_multipart([topic.encode("utf-8"), payload])

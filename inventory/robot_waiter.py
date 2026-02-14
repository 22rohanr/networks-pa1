import threading
from typing import Dict, Set

class RobotWaiter:
    def __init__(self, expected_robots: int = 5):
        self.expected = expected_robots
        self._lock = threading.Lock()
        self._cv = threading.Condition(self._lock)
        self._received: Dict[str, Set[str]] = {}

    def init_request(self, request_id: str):
        with self._lock:
            self._received[request_id] = set()

    def mark_received(self, request_id: str, robot_id: str):
        with self._lock:
            if request_id not in self._received:
                self._received[request_id] = set()
            self._received[request_id].add(robot_id)
            self._cv.notify_all()

    def wait_all(self, request_id: str, timeout_s: float) -> bool:
        with self._cv:
            return self._cv.wait_for(
                lambda: len(self._received.get(request_id, set())) >= self.expected,
                timeout=timeout_s
            )

    def cleanup(self, request_id: str):
        with self._lock:
            self._received.pop(request_id, None)

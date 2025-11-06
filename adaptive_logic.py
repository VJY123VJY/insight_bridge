import time
from collections import deque
from utils import send_with_backoff


class AdaptiveTransmitter:
    """Adaptive transmitter that adjusts send interval based on recent failures and latency.

    It keeps a sliding window of recent results (success + latency) and increases/decreases
    the send interval accordingly.
    """

    def __init__(self, window_size=10, base_interval=2.0):
        self.window_size = window_size
        self.base_interval = base_interval
        self.results = deque(maxlen=window_size)  # store dicts {success, latency}
        self.send_interval = base_interval

    def record_result(self, success, latency):
        self.results.append({"success": bool(success), "latency": latency})

    def compute_metrics(self):
        if not self.results:
            return {"failure_rate": 0.0, "avg_latency": None}
        failures = sum(1 for r in self.results if not r["success"])
        latencies = [r["latency"] for r in self.results if r["latency"] is not None]
        avg_latency = sum(latencies) / len(latencies) if latencies else None
        failure_rate = failures / len(self.results)
        return {"failure_rate": failure_rate, "avg_latency": avg_latency}

    def adjust_interval(self):
        metrics = self.compute_metrics()
        # If failure rate increases, slow down (increase interval). If low failure rate, speed up.
        failure_rate = metrics["failure_rate"]
        avg_latency = metrics["avg_latency"] or 0

        # simple heuristic: interval = base + failure_weight + latency_weight
        latency_weight = min(avg_latency / 1.0, 5) if avg_latency else 0
        failure_weight = failure_rate * 10
        self.send_interval = max(1.0, self.base_interval + failure_weight + latency_weight)

    def send_event(self, event):
        result = send_with_backoff(event)
        self.record_result(result.get("success"), result.get("latency"))
        self.adjust_interval()
        return result

    def run(self, event_generator, iterations=20):
        """Send events produced by event_generator (callable yielding events)."""
        for _ in range(iterations):
            event = next(event_generator)
            res = self.send_event(event)
            print(f"Adaptive send: success={res.get('success')}, latency={res.get('latency')}")
            time.sleep(self.send_interval)

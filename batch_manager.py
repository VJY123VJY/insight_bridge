import time
import threading
from utils import exponential_backoff_request
from env_config import BATCH_SIZE, TIME_WINDOW


class BatchManager:
    """Thread-safe in-memory batch manager with background flusher.

    add_event(event): Add event to buffer; flushes asynchronously when size threshold met.
    flush(): synchronous flush that sends current buffer immediately.
    stop(): stop background flusher thread.
    """

    def __init__(self):
        self.buffer = []
        self.lock = threading.Lock()
        self.last_flush = time.time()
        self._stop_event = threading.Event()
        self._flusher = threading.Thread(target=self._run_flusher, daemon=True)
        self._flusher.start()

    def add_event(self, event):
        with self.lock:
            self.buffer.append(event)
            if len(self.buffer) >= BATCH_SIZE:
                self._flush_async()

    def _run_flusher(self):
        while not self._stop_event.is_set():
            time.sleep(1)
            now = time.time()
            with self.lock:
                if self.buffer and (now - self.last_flush) >= TIME_WINDOW:
                    self._flush_async()

    def _flush_async(self):
        batch = self._drain_buffer()
        if not batch:
            return
        # send in background to avoid blocking caller
        threading.Thread(target=self._send_batch, args=(batch,), daemon=True).start()

    def _drain_buffer(self):
        with self.lock:
            if not self.buffer:
                return None
            batch = self.buffer.copy()
            self.buffer.clear()
            self.last_flush = time.time()
            return batch

    def _send_batch(self, batch):
        # Prefer detailed send so we can log latency and status
        try:
            from utils import send_with_backoff
            result = send_with_backoff(batch)
            if result.get("success"):
                print(f"Batch sent successfully (count={len(batch)})")
            else:
                print(f"Batch failed after retries: status={result.get('status')}")
        except Exception as e:
            print(f"Error sending batch: {e}")

    def flush(self):
        """Synchronous flush: drain buffer and send immediately."""
        batch = self._drain_buffer()
        if batch:
            exponential_backoff_request(batch)

    def stop(self):
        self._stop_event.set()
        self._flusher.join(timeout=2)

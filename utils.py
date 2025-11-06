import time
import random
import requests
from auth import get_auth_headers
from env_config import API_ENDPOINT


def send_with_backoff(payload, max_retries=5):
    """Send payload to API_ENDPOINT with exponential backoff and jitter.

    Returns a dict: {"success": bool, "latency": float_or_None, "status": int_or_None, "text": str}
    """
    delay = 1.0
    for attempt in range(1, max_retries + 1):
        start = time.time()
        try:
            response = requests.post(API_ENDPOINT, json=payload, headers=get_auth_headers(), timeout=10)
            latency = time.time() - start
            status = response.status_code
            if 200 <= status < 300:
                print(f" Sent successfully (status={status}, latency={latency:.2f}s): {payload}")
                return {"success": True, "latency": latency, "status": status, "text": response.text}
            else:
                print(f" Server error {status}: {response.text} (attempt {attempt}/{max_retries})")
                result = {"success": False, "latency": latency, "status": status, "text": response.text}
        except requests.RequestException as e:
            latency = time.time() - start
            print(f" Network error on attempt {attempt}/{max_retries}: {e}")
            result = {"success": False, "latency": None, "status": None, "text": str(e)}

        if attempt < max_retries:
            time.sleep(delay)
            # exponential backoff with jitter
            delay *= 2 + random.uniform(0, 0.5)

    print(" Failed after retries.")
    return result


def exponential_backoff_request(payload, max_retries=5):
    """Compatibility wrapper: returns True on success, False otherwise."""
    res = send_with_backoff(payload, max_retries=max_retries)
    return bool(res and res.get("success"))

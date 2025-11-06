import json
from env_config import API_ENDPOINT, API_KEY
from utils import send_with_backoff


def send_batch(events):
    # prefer send_with_backoff for consistent retry behavior
    result = send_with_backoff(events)
    if result.get("success"):
        print("🔗 Batch sent successfully", result)
    else:
        print("🔗 Batch failed", result)

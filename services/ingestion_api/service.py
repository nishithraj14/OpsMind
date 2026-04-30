import hashlib
import json
import time
from .queue import redis_client, push_to_queue


DEDUP_TTL = 60  # seconds


def generate_hash(event: dict) -> str:
    event_str = json.dumps(event, sort_keys=True, default=str)
    return hashlib.sha256(event_str.encode()).hexdigest()


def process_alert(event: dict):
    event_hash = generate_hash(event)

    # dedup check
    if redis_client.get(event_hash):
        return {"status": "duplicate"}

    redis_client.setex(event_hash, DEDUP_TTL, "1")

    push_to_queue(event)

    return {"status": "queued"}
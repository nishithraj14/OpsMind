import os
import json
import redis
from dotenv import load_dotenv

load_dotenv()

redis_client = redis.from_url(os.getenv("REDIS_URL"))
QUEUE_NAME = os.getenv("REDIS_QUEUE_NAME")


def push_to_queue(event: dict):
    redis_client.lpush(QUEUE_NAME, json.dumps(event, default=str))


from fastapi import APIRouter
from pydantic import BaseModel
import redis
import os
import json
import uuid
from datetime import datetime
from dotenv import load_dotenv

load_dotenv()  # 🔥 IMPORTANT

router = APIRouter()

redis_client = redis.from_url(os.getenv("REDIS_URL"))
QUEUE_NAME = os.getenv("REDIS_QUEUE_NAME")


class Alert(BaseModel):
    service: str
    type: str
    severity: str
    description: str


@router.post("/webhook")
async def receive_alert(alert: Alert):
    event = alert.dict()

    event["alert_id"] = str(uuid.uuid4())
    event["created_at"] = str(datetime.utcnow())
    event["metadata"] = event.copy()

    redis_client.lpush(QUEUE_NAME, json.dumps(event))

    return {
        "message": "alert received",
        "result": {"status": "queued"}
    }
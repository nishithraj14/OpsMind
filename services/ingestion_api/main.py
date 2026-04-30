import os
import json
import uuid
import datetime
import redis

from fastapi import FastAPI, Request
from dotenv import load_dotenv

load_dotenv()

app = FastAPI()

# 🔥 Redis (Upstash)
redis_client = redis.from_url(
    os.getenv("REDIS_URL"),
    decode_responses=True,
    ssl_cert_reqs=None
)

QUEUE_NAME = "alerts_queue"


# ---------------- ALERT WEBHOOK ----------------
@app.post("/webhook")
async def webhook(request: Request):
    data = await request.json()

    alert = {
        "service": data.get("service"),
        "type": data.get("type"),
        "severity": data.get("severity"),
        "description": data.get("description"),
        "alert_id": str(uuid.uuid4()),
        "created_at": str(datetime.datetime.utcnow()),
        "metadata": data
    }

    print("\n🚨 Received Alert:", alert)

    redis_client.lpush(QUEUE_NAME, json.dumps(alert))

    return {"status": "queued"}


# ---------------- SLACK ACTION (FEEDBACK LOOP) ----------------
@app.post("/slack/actions")
async def slack_actions(request: Request):
    print("\n🔥 SLACK ACTION HIT")

    form = await request.form()
    payload = json.loads(form.get("payload"))

    print("👉 FULL PAYLOAD:", payload)

    action = payload["actions"][0]["value"]

    print("👉 BUTTON CLICKED:", action)

    # 🔥 Map feedback
    success = True if action == "resolved" else False

    print("👉 Feedback success:", success)

    # 🔥 Extract context (if available)
    try:
        original_text = payload["message"]["blocks"][0]["text"]["text"]
    except:
        original_text = "unknown"

    # 🔥 Store feedback (basic structure)
    feedback_record = {
        "feedback_id": str(uuid.uuid4()),
        "success": success,
        "raw_message": original_text,
        "created_at": str(datetime.datetime.utcnow())
    }

    print("🧠 Feedback captured:", feedback_record)

    # 🔥 Re-trigger if NOT resolved
    if not success:
        print("🚨 NOT RESOLVED → RE-TRIGGER")

        redis_client.lpush(
            QUEUE_NAME,
            json.dumps({
                "service": "feedback",
                "type": "manual_reanalysis",
                "severity": "high",
                "description": "User marked NOT resolved",
                "alert_id": str(uuid.uuid4()),
                "created_at": str(datetime.datetime.utcnow()),
                "metadata": {"source": "slack_feedback"}
            })
        )

    return {"status": "ok"}
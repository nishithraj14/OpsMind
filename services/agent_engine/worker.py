import time
import json
import os
import redis

from dotenv import load_dotenv

from services.notification.slack_notifier import send_slack_alert
from services.agent_engine.learning_engine import adjust_confidence

load_dotenv()

# 🔥 Redis (Upstash compatible)
redis_client = redis.from_url(
    os.getenv("REDIS_URL"),
    decode_responses=True,
    ssl_cert_reqs=None
)

QUEUE_NAME = "alerts_queue"


def process(alert):
    print(f"\n🚨 Processing Alert: {alert}")

    # 🔹 Base AI decision (replace later with full agent pipeline)
    decision = {
        "root_cause": "DB overload",
        "confidence": 0.75,
        "recommended_steps": [
            "Check DB connections",
            "Restart DB",
            "Scale service"
        ]
    }

    print("🧠 Base Decision:", decision)

    # 🔥 Apply learning adjustment
    try:
        adjusted_conf = adjust_confidence(
            decision["confidence"],
            decision["root_cause"]
        )
        decision["confidence"] = adjusted_conf
        print("📈 Adjusted Confidence:", adjusted_conf)

    except Exception as e:
        print("❌ Learning error:", e)

    # 🔥 Send to Slack
    try:
        print("📡 Sending to Slack...")
        send_slack_alert(alert, decision)
        print("✅ Slack sent successfully")

    except Exception as e:
        print("❌ Slack error:", e)


def worker_loop():
    print("🚀 Worker started...")

    while True:
        try:
            # 🔥 IMPORTANT: RPOP prevents duplication
            alert_json = redis_client.rpop(QUEUE_NAME)

            if alert_json:
                alert = json.loads(alert_json)
                process(alert)
            else:
                time.sleep(1)

        except Exception as e:
            print("❌ Worker error:", e)
            time.sleep(2)


if __name__ == "__main__":
    worker_loop()
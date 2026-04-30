import os
import requests
import json
from dotenv import load_dotenv

load_dotenv()

SLACK_BOT_TOKEN = os.getenv("SLACK_BOT_TOKEN")
SLACK_CHANNEL = os.getenv("SLACK_CHANNEL")


def send_slack_alert(alert, decision, steps=None):
    url = "https://slack.com/api/chat.postMessage"

    steps_text = "\n".join([f"• {s}" for s in steps]) if steps else "No steps"

    payload = {
        "channel": SLACK_CHANNEL,
        "blocks": [
            {
                "type": "section",
                "text": {
                    "type": "mrkdwn",
                    "text": f"""
🚨 *Incident Detected*

*Service:* {alert.get("service")}
*Type:* {alert.get("type")}
*Severity:* {alert.get("severity")}
"""
                }
            },
            {
                "type": "section",
                "text": {
                    "type": "mrkdwn",
                    "text": f"""
🧠 *AI Diagnosis*
*Root Cause:* {decision.get("root_cause")}
*Confidence:* {decision.get("confidence")}
"""
                }
            },
            {
                "type": "section",
                "text": {
                    "type": "mrkdwn",
                    "text": f"""
🛠️ *Actions*
{steps_text}
"""
                }
            },
            {
                "type": "actions",
                "elements": [
                    {
                        "type": "button",
                        "text": {"type": "plain_text", "text": "✅ Resolved"},
                        "style": "primary",
                        "value": json.dumps({
                            "success": True,
                            "alert": alert,
                            "decision": decision
                        })
                    },
                    {
                        "type": "button",
                        "text": {"type": "plain_text", "text": "❌ Not Resolved"},
                        "style": "danger",
                        "value": json.dumps({
                            "success": False,
                            "alert": alert,
                            "decision": decision
                        })
                    }
                ]
            }
        ]
    }

    headers = {
        "Authorization": f"Bearer {SLACK_BOT_TOKEN}",
        "Content-Type": "application/json"
    }

    response = requests.post(url, headers=headers, json=payload)

    if not response.json().get("ok"):
        print("❌ Slack error:", response.text)
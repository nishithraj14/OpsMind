import requests
import json
import os
from dotenv import load_dotenv

load_dotenv()

SLACK_BOT_TOKEN = os.getenv("SLACK_BOT_TOKEN")
SLACK_CHANNEL = os.getenv("SLACK_CHANNEL")


def send_slack_alert(alert, decision):
    try:
        headers = {
            "Authorization": f"Bearer {SLACK_BOT_TOKEN}",
            "Content-Type": "application/json"
        }

        payload = {
            "channel": SLACK_CHANNEL,
            "text": "🚨 Incident Alert",
            "blocks": [
                {
                    "type": "section",
                    "text": {
                        "type": "mrkdwn",
                        "text": f"""
🚨 *Incident Detected*

*Service:* {alert.get('service')}
*Type:* {alert.get('type')}
*Severity:* {alert.get('severity')}
"""
                    }
                },
                {
                    "type": "section",
                    "text": {
                        "type": "mrkdwn",
                        "text": f"""
🧠 *AI Diagnosis*
*Root Cause:* {decision.get('root_cause')}
*Confidence:* {decision.get('confidence')}
"""
                    }
                },
                {
                    "type": "actions",
                    "block_id": "feedback_block",
                    "elements": [
                        {
                            "type": "button",
                            "text": {"type": "plain_text", "text": "✅ Resolved"},
                            "style": "primary",
                            "value": "resolved",
                            "action_id": "resolved_btn"
                        },
                        {
                            "type": "button",
                            "text": {"type": "plain_text", "text": "❌ Not Resolved"},
                            "style": "danger",
                            "value": "not_resolved",
                            "action_id": "not_resolved_btn"
                        }
                    ]
                }
            ]
        }

        res = requests.post(
            "https://slack.com/api/chat.postMessage",
            headers=headers,
            json=payload
        )

        print("📩 Slack sent:", res.status_code, res.text)

    except Exception as e:
        print("❌ Slack error:", e)
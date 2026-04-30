from fastapi import APIRouter, Request
from fastapi.responses import JSONResponse
from core.utils.feedback import store_feedback
import json

router = APIRouter()


@router.post("/slack/actions")
async def slack_actions(request: Request):
    print("🔥 Slack endpoint HIT")

    try:
        form = await request.form()
        print("FORM:", form)

        payload_str = form.get("payload")

        if not payload_str:
            print("❌ No payload received")
            return JSONResponse({"text": "No payload"}, status_code=200)

        payload = json.loads(payload_str)
        print("PAYLOAD:", payload)

        action = payload["actions"][0]

        # 🔥 IMPORTANT: value is JSON string
        data = json.loads(action["value"])
        print("DATA:", data)

        store_feedback(
            data.get("alert"),
            data.get("decision"),
            data.get("success")
        )

        return JSONResponse({
            "text": "✅ Feedback stored successfully"
        })

    except Exception as e:
        print("❌ Slack action error:", e)

        return JSONResponse(
            {"text": "❌ Error processing"},
            status_code=200  # Slack requires 200
        )
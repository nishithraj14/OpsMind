import os
import json
import psycopg2
from dotenv import load_dotenv
from core.utils.metrics import record_feedback

load_dotenv()


def store_feedback(alert, decision, success):
    conn = psycopg2.connect(os.getenv("DATABASE_URL"))
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO feedback (alert, decision, success)
        VALUES (%s, %s, %s)
    """, (
        json.dumps(alert),        # ✅ CRITICAL FIX
        json.dumps(decision),     # ✅ CRITICAL FIX
        success
    ))

    conn.commit()
    cursor.close()
    conn.close()


async def feedback_agent(state):
    print("Feedback Agent running")

    alert = state.get("alert", {})
    decision = state.get("final_decision", {})

    confidence = decision.get("confidence", 0)

    if confidence >= 0.7:
        success = True
    elif confidence <= 0.4:
        success = False
    else:
        success = True

    print(f"🧠 Feedback decision: success={success}")

    try:
        store_feedback(alert, decision, success)
        record_feedback(success)
        print("✅ Feedback stored in DB")   # 👈 YOU MUST SEE THIS
    except Exception as e:
        print(f"❌ Feedback storage error: {e}")

    return state
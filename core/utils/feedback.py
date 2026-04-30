from core.utils.db import get_db_connection
import json


def store_feedback(alert, decision, success):
    print("🧠 Storing feedback...")

    try:
        conn = get_db_connection()
        cur = conn.cursor()

        cur.execute(
            """
            INSERT INTO feedback (alert, decision, success)
            VALUES (%s, %s, %s)
            """,
            (
                json.dumps(alert),
                json.dumps(decision),
                success
            )
        )

        conn.commit()

        print("✅ Feedback stored in DB")

        cur.close()
        conn.close()

    except Exception as e:
        print("❌ DB ERROR:", e)
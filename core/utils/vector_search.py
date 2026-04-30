import os
import psycopg2
from dotenv import load_dotenv

load_dotenv()


def get_connection():
    return psycopg2.connect(os.getenv("DATABASE_URL"))


def search_feedback(query_text: str):
    """
    Fetch recent feedback records for similarity reasoning.
    (Simple version — no embedding yet)
    """

    try:
        conn = get_connection()
        cursor = conn.cursor()

        cursor.execute("""
            SELECT alert, decision, success
            FROM feedback
            ORDER BY created_at DESC
            LIMIT 10
        """)

        rows = cursor.fetchall()

        results = []
        for row in rows:
            alert, decision, success = row

            results.append({
                "alert": alert,
                "decision": decision,
                "success": success
            })

        cursor.close()
        conn.close()

        return results

    except Exception as e:
        print(f"❌ Feedback search error: {e}")
        return []
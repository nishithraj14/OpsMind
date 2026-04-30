import os
import json
from sqlalchemy import create_engine, text
from dotenv import load_dotenv

load_dotenv()

engine = create_engine(os.getenv("DATABASE_URL"))


def get_feedback_stats(root_cause: str):
    """
    Returns success / failure counts for a root cause
    """

    query = text("""
        SELECT 
            COUNT(*) FILTER (WHERE success = true) AS success_count,
            COUNT(*) FILTER (WHERE success = false) AS failure_count
        FROM feedback
        WHERE decision->>'root_cause' = :root_cause
    """)

    with engine.connect() as conn:
        result = conn.execute(query, {"root_cause": root_cause}).fetchone()

    success = result.success_count or 0
    failure = result.failure_count or 0

    return success, failure


def adjust_confidence(base_confidence, root_cause):
    """
    Adjust confidence based on feedback history
    """

    success, failure = get_feedback_stats(root_cause)

    total = success + failure

    if total == 0:
        return base_confidence  # no history

    success_rate = success / total

    # 🔥 BOOST / PENALIZE
    adjusted = base_confidence * (0.8 + 0.4 * success_rate)

    return round(min(adjusted, 1.0), 2)
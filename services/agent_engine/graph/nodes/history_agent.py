from core.utils.vector_search import search_feedback


async def history_agent(state):
    print("History Agent running")

    alert = state["alert"]
    alert_type = alert["type"]

    results = search_feedback(alert_type)

    if not results:
        return {
            "history_analysis": {
                "root_issue": "Unknown",
                "confidence": 0.2,
                "evidence": "no past data",
                "source": "history",
                "learning_weight": 0.0
            }
        }

    score_map = {}

    for r in results:
        decision = r["decision"]
        success = r["success"]

        root = decision.get("root_cause", "Unknown")

        if root not in score_map:
            score_map[root] = 0

        if success:
            score_map[root] += 2   # reward
        else:
            score_map[root] -= 1   # penalty

    # pick best learned cause
    best_cause = max(score_map, key=score_map.get)
    best_score = score_map[best_cause]

    confidence = min(0.9, 0.3 + (best_score * 0.1))

    return {
        "history_analysis": {
            "root_issue": best_cause,
            "confidence": confidence,
            "evidence": "learned from past feedback",
            "source": "history",
            "learning_weight": best_score
        }
    }
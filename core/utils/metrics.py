metrics = {
    "total_alerts": 0,
    "success": 0,
    "failure": 0
}


def record_alert():
    metrics["total_alerts"] += 1


def record_feedback(success: bool):
    if success:
        metrics["success"] += 1
    else:
        metrics["failure"] += 1


def get_metrics():
    return metrics
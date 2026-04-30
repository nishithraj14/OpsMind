def build_query(alert: dict):
    service = alert.get("service", "")
    alert_type = alert.get("type", "")
    description = alert.get("description", "")

    # domain expansion (important)
    keywords = [
        "database",
        "connections",
        "cpu usage",
        "latency",
        "timeouts",
        "resource usage"
    ]

    return f"""
    {service} {alert_type} {description}
    {' '.join(keywords)}
    root cause logs errors
    """
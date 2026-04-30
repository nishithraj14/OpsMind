async def runbook_agent(state):
    print("Runbook Agent running")

    alert_type = state["alert"]["type"]

    runbooks = {
        "DBConnectionError": {
            "root_issue": "database connection saturation",
            "steps": [
                "Check active DB connections",
                "Restart DB if needed",
                "Increase connection pool"
            ]
        },
        "HighCPU": {
            "root_issue": "high compute load",
            "steps": [
                "Check CPU usage by process",
                "Scale service",
                "Optimize queries"
            ]
        },
        "LatencySpike": {
            "root_issue": "service latency increase",
            "steps": [
                "Check response time metrics",
                "Inspect downstream services",
                "Scale service"
            ]
        }
    }

    data = runbooks.get(alert_type, {
        "root_issue": "generic issue",
        "steps": ["Investigate logs"]
    })

    return {
        "runbook_analysis": {
            "root_issue": data["root_issue"],
            "confidence": 0.5,
            "steps": data["steps"],
            "source": "runbook"
        }
    }
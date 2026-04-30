import requests
import time
import json

BASE_URL = "http://127.0.0.1:8000"
ENDPOINT = f"{BASE_URL}/webhook"

alerts = [
    {
        "service": "payments-service",
        "type": "DBConnectionError",
        "severity": "critical",
        "description": "Too many DB connections"
    },
    {
        "service": "payments-service",
        "type": "HighCPU",
        "severity": "critical",
        "description": "CPU above 95%"
    },
    {
        "service": "payments-service",
        "type": "LatencySpike",
        "severity": "warning",
        "description": "Response time increased"
    }
]

print("🚀 Sending test alerts...\n")

for alert in alerts:
    print(f"🚨 Sending: {alert['type']}")

    try:
        res = requests.post(ENDPOINT, json=alert)
        print(f"✅ Status: {res.status_code}")

        try:
            print(json.dumps(res.json(), indent=2))
        except:
            print(res.text)

    except Exception as e:
        print(f"❌ Error: {e}")

    print("-" * 40)
    time.sleep(2)

print("\n🎯 Done sending alerts")
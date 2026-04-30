from core.utils.llm import call_llm
import json
import re


async def log_agent(state):
    print("Log Agent running")

    alert = state["alert"]

    prompt = f"""
You are an SRE expert.

Analyze the alert and infer the most likely root issue.

Return ONLY JSON:

{{
  "root_issue": "...",
  "confidence": 0.0,
  "evidence": "..."
}}

Alert:
Service: {alert["service"]}
Type: {alert["type"]}
Description: {alert["description"]}
"""

    response = call_llm(prompt)

    match = re.search(r"\{.*\}", response, re.DOTALL)

    try:
        parsed = json.loads(match.group()) if match else {}
    except:
        parsed = {}

    parsed["source"] = "log"

    return {"log_analysis": parsed}
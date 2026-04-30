from core.utils.llm import call_llm
import json
import re


async def validator(state):
    print("Validator running")

    decision = state.get("final_decision", {})

    prompt = f"""
You are a strict SRE validator.

Check if the diagnosis is logically consistent.

Return ONLY JSON:

{{
  "valid": true/false,
  "confidence_adjustment": 0.0,
  "reason": "..."
}}

Decision:
{decision}
"""

    response = call_llm(prompt)

    match = re.search(r"\{.*\}", response, re.DOTALL)

    try:
        parsed = json.loads(match.group()) if match else {}
    except:
        parsed = {}

    if not parsed.get("valid", True):
        decision["confidence"] = max(0, decision.get("confidence", 0) - 0.2)
        decision["status"] = "uncertain"

    return {"final_decision": decision}
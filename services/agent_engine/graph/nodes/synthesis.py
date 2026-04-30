from core.utils.llm import call_llm
import json
import re


async def synthesis(state):
    print("Synthesis running")

    log = state.get("log_analysis", {})
    history = state.get("history_analysis", {})
    runbook = state.get("runbook_analysis", {})
    learning_boost = history.get("learning_weight", 0)
    prompt = f"""
You are an expert SRE system.

You are given signals + learning weight.

Learning weight indicates how strongly past incidents support a cause.

IMPORTANT:
- If learning_weight is high → trust history more
- If learning_weight is low/negative → reduce trust

Return JSON:

{{
  "root_cause": "...",
  "confidence": 0.0,
  "reasoning": "...",
  "recommended_steps": ["..."]
}}

Signals:

Log Agent:
{log}

History Agent:
{history}

Runbook Agent:
{runbook}

Learning Weight: {learning_boost}
"""

    response = call_llm(prompt)

    match = re.search(r"\{.*\}", response, re.DOTALL)

    try:
        parsed = json.loads(match.group()) if match else {}
    except:
        parsed = {}

    parsed["status"] = "valid"

    return {"final_decision": parsed}
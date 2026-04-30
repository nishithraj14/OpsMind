from typing import TypedDict, Optional, Dict


class AgentState(TypedDict):
    alert: Dict

    log_analysis: Optional[Dict]
    runbook_analysis: Optional[Dict]
    history_analysis: Optional[Dict]

    final_decision: Optional[Dict]
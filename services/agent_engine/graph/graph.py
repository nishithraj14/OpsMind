from langgraph.graph import StateGraph

from .state import AgentState
from .nodes.supervisor import supervisor
from .nodes.log_agent import log_agent
from .nodes.runbook_agent import runbook_agent
from .nodes.history_agent import history_agent
from .nodes.synthesis import synthesis
from .nodes.validator import validator
from .nodes.feedback_agent import feedback_agent  # ✅ NEW


def build_graph():
    builder = StateGraph(AgentState, is_async=True)

    # 🔹 Nodes
    builder.add_node("supervisor", supervisor)
    builder.add_node("log_agent", log_agent)
    builder.add_node("runbook_agent", runbook_agent)
    builder.add_node("history_agent", history_agent)
    builder.add_node("synthesis", synthesis)
    builder.add_node("validator", validator)
    builder.add_node("feedback", feedback_agent)  # ✅ NEW

    # 🔹 Entry
    builder.set_entry_point("supervisor")

    # 🔹 Parallel execution
    builder.add_edge("supervisor", "log_agent")
    builder.add_edge("supervisor", "runbook_agent")
    builder.add_edge("supervisor", "history_agent")

    # 🔹 Merge
    builder.add_edge("log_agent", "synthesis")
    builder.add_edge("runbook_agent", "synthesis")
    builder.add_edge("history_agent", "synthesis")

    # 🔹 Final stages
    builder.add_edge("synthesis", "validator")
    builder.add_edge("validator", "feedback")  # ✅ NEW

    return builder.compile()
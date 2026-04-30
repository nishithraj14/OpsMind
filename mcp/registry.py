from .tools.logs import query_logs
from .tools.knowledge import search_knowledge
from .tools.incidents import search_incidents

TOOL_REGISTRY = {
    "query_logs": query_logs,
    "search_knowledge": search_knowledge,
    "search_incidents": search_incidents,
}
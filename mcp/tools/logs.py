from core.utils.vector_search import search_documents
from core.utils.query_builder import build_query


async def query_logs(payload: dict):
    query = build_query(payload)

    service = payload.get("service")

    results = search_documents(query, service=service)

    return "\n".join([r["content"] for r in results])
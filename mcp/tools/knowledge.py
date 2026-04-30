from core.utils.vector_search import search_documents


async def search_knowledge(payload: dict):
    query = payload.get("query", "runbook")

    results = search_documents(query)

    return "\n".join([r["content"] for r in results])
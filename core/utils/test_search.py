from core.utils.vector_search import search_documents

query = "payments service high cpu database connection issue"

results = search_documents(query, service="payments-service")

for i, r in enumerate(results):
    print(f"\n--- Result {i+1} ---")
    print(r["content"])
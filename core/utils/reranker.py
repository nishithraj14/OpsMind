def rerank_results(query, results):
    query_terms = query.lower().split()

    scored = []

    for r in results:
        content = r["content"].lower()

        score = sum(1 for term in query_terms if term in content)

        scored.append((score, r))

    # sort by score (descending)
    scored.sort(key=lambda x: x[0], reverse=True)

    return [r for _, r in scored[:5]]
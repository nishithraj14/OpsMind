from core.ingestion.loader import load_json
from core.ingestion.chunker import chunk_text
from core.ingestion.embedder import embed_text
from core.utils.db import get_db_connection
import json
import time


def process_logs(file_path):
    data = load_json(file_path)
    docs = []

    for log in data:
        text = f"{log.get('level')} {log.get('service')} {log.get('message')}"
        chunks = chunk_text(text)

        for chunk in chunks:
            docs.append({
                "content": chunk,
                "metadata": log
            })

    return docs


def process_runbooks(file_path):
    data = load_json(file_path)
    docs = []

    for rb in data:
        text = f"{rb.get('title')} {rb.get('content')}"
        chunks = chunk_text(text)

        for chunk in chunks:
            docs.append({
                "content": chunk,
                "metadata": rb
            })

    return docs


def insert_documents(docs):
    print("📦 Starting DB insert...")

    conn = get_db_connection()
    cur = conn.cursor()

    for i, doc in enumerate(docs):
        try:
            # Progress log every 20 docs
            if i % 20 == 0:
                print(f"🔄 Processing {i}/{len(docs)}")

            # Try embedding
            embedding = embed_text(doc["content"])

        except Exception as e:
            print(f"⚠️ Embedding failed at {i}: {e}")
            # fallback embedding to avoid crash
            embedding = [0.0] * 1536

        try:
            cur.execute(
                "INSERT INTO documents (content, embedding, metadata) VALUES (%s, %s, %s)",
                (doc["content"], embedding, json.dumps(doc["metadata"]))
            )
        except Exception as db_error:
            print(f"❌ DB insert failed at {i}: {db_error}")
            continue

    conn.commit()
    cur.close()
    conn.close()

    print("✅ DB insert complete")


def run_pipeline():
    print("🚀 Starting ingestion...")

    logs = process_logs("data/raw/logs.json")
    runbooks = process_runbooks("data/raw/runbooks.json")

    all_docs = logs + runbooks

    print(f"📊 Total docs: {len(all_docs)}")

    # 🔥 TEMP (for faster debug, comment later)
    # all_docs = all_docs[:200]

    insert_documents(all_docs)

    print("🎉 Ingestion complete")


if __name__ == "__main__":
    run_pipeline()
import os
import asyncio
import httpx
import psycopg2
import redis
from dotenv import load_dotenv

load_dotenv()

# ---------------------------
# 1. OPENAI TEST
# ---------------------------
async def test_openai():
    print("\n🔹 Testing OpenAI...")
    try:
        headers = {
            "Authorization": f"Bearer {os.getenv('OPENAI_API_KEY')}"
        }
        async with httpx.AsyncClient() as client:
            res = await client.get("https://api.openai.com/v1/models", headers=headers)
            print("OpenAI:", res.status_code)
    except Exception as e:
        print("OpenAI Error:", e)


# ---------------------------
# 2. LANGSMITH TEST
# ---------------------------
def test_langsmith():
    print("\n🔹 Testing LangSmith...")
    key = os.getenv("LANGCHAIN_API_KEY")
    print("LangSmith key present:", bool(key))


# ---------------------------
# 3. POSTGRES (NEON)
# ---------------------------
def test_postgres():
    print("\n🔹 Testing PostgreSQL...")
    try:
        conn = psycopg2.connect(
            host=os.getenv("POSTGRES_HOST"),
            port=os.getenv("POSTGRES_PORT"),
            dbname=os.getenv("POSTGRES_DB"),
            user=os.getenv("POSTGRES_USER"),
            password=os.getenv("POSTGRES_PASSWORD"),
            sslmode="require"
        )
        cur = conn.cursor()
        cur.execute("SELECT version();")
        print("Postgres connected:", cur.fetchone())
        cur.close()
        conn.close()
    except Exception as e:
        print("Postgres Error:", e)


# ---------------------------
# 4. REDIS (UPSTASH)
# ---------------------------
def test_redis():
    print("\n🔹 Testing Redis...")
    try:
        r = redis.from_url(os.getenv("REDIS_URL"))
        r.set("test_key", "working")
        print("Redis:", r.get("test_key"))
    except Exception as e:
        print("Redis Error:", e)


# ---------------------------
# 5. ELASTIC CLOUD
# ---------------------------
async def test_elastic():
    print("\n🔹 Testing Elastic...")
    try:
        headers = {
            "Authorization": f"ApiKey {os.getenv('ELASTIC_API_KEY')}"
        }
        async with httpx.AsyncClient() as client:
            res = await client.get(f"{os.getenv('ELASTIC_HOST')}", headers=headers)
            print("Elastic:", res.status_code)
    except Exception as e:
        print("Elastic Error:", e)


# ---------------------------
# 6. SLACK WEBHOOK
# ---------------------------
async def test_slack():
    print("\n🔹 Testing Slack...")
    try:
        payload = {"text": "✅ OpsMind test message"}
        async with httpx.AsyncClient() as client:
            res = await client.post(os.getenv("SLACK_WEBHOOK_URL"), json=payload)
            print("Slack:", res.status_code)
    except Exception as e:
        print("Slack Error:", e)


# ---------------------------
# RUN ALL TESTS
# ---------------------------
async def main():
    await test_openai()
    test_langsmith()
    test_postgres()
    test_redis()
    await test_elastic()
    await test_slack()


if __name__ == "__main__":
    asyncio.run(main())
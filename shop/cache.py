import hashlib
import os

import redis

from .llm import ask_sql

r = redis.from_url(os.getenv("REDIS_URL"))  # Upstash Redis, rediss:// — шифрланған қосылым


def cache_key(question):
    norm = " ".join(question.lower().split())  # бос орын мен регистр әсер етпейді
    return "sql:" + hashlib.sha256(norm.encode()).hexdigest()


def cached_answer(question):  # LLM жауабы = SQL; бірдей сұраққа LLM қайта шақырылмайды
    key = cache_key(question)
    if (hit := r.get(key)) is not None:
        return hit.decode(), True
    sql = ask_sql(question)
    r.set(key, sql, ex=24 * 3600)  # 24 сағат сақталады
    return sql, False

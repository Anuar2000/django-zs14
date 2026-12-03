import os

from openai import OpenAI

from .guard import extract_sql, validate_sql
from .prompts import SYSTEM, EXAMPLES
from .schema import schema_text

# Мекенжай, кілт және модель атауы .env файлынан алынады
client = OpenAI(base_url=os.getenv("LLM_BASE_URL"),
                api_key=os.getenv("LLM_API_KEY", "none"),
                timeout=180, max_retries=1)  # timeout: бір сұранысқа ең көбі 180 секунд

STATS = {"calls": 0, "in": 0, "out": 0}  # LLM шақыру саны және токендер (өлшеу үшін)


def ask_llm(system, user):
    # Gemini «ойлау» модельдері үшін: LLM_REASONING=low жылдамырақ жауап береді
    extra = {}
    if os.getenv("LLM_REASONING"):
        extra["reasoning_effort"] = os.getenv("LLM_REASONING")
    r = client.chat.completions.create(
        model=os.getenv("LLM_MODEL"),
        temperature=0,  # бір сұраққа әр жолы бірдей жауап
        messages=[
            {"role": "system", "content": system},
            {"role": "user", "content": user}],
        **extra)
    STATS["calls"] += 1
    STATS["in"] += r.usage.prompt_tokens
    STATS["out"] += r.usage.completion_tokens
    return r.choices[0].message.content


# Сұрақтан тексерілген SQL жасаймыз
def ask_sql(question, variant=2):  # variant=1: тек схема, variant=2: схема + ережелер + мысалдар
    if variant == 1:
        system = SYSTEM.format(schema=schema_text(notes=False))
    else:
        system = SYSTEM.format(schema=schema_text()) + EXAMPLES
    raw = ask_llm(system, f"Сұрақ: {question}")
    return validate_sql(extract_sql(raw))

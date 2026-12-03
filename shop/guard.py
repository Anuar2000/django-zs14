import re

from django.db import connections

BAD = re.compile(r"\b(insert|update|delete|drop|alter|create|truncate|grant)\b", re.I)
ALLOWED = {"shop_customer", "shop_product", "shop_order", "shop_orderitem"}


# LLM жауабынан ```sql ... ``` ішіндегі мәтінді аламыз
def extract_sql(text):
    m = re.search(r"```(?:sql)?\s*(.*?)```", text, re.S | re.I)
    return (m.group(1) if m else text).strip()


# SQL-ді тексереміз: ереже бұзылса ValueError
def validate_sql(sql):
    sql = sql.strip().rstrip(";").strip()
    if "NO_ANSWER" in sql:
        raise ValueError("Сұраққа жауап жоқ")
    if ";" in sql:
        raise ValueError("Тек бір сұраныс рұқсат")
    if not re.match(r"(select|with)\b", sql, re.I):
        raise ValueError("Тек SELECT рұқсат")
    if BAD.search(sql):
        raise ValueError("Тыйым салынған операция")
    # FROM және JOIN-нан кейінгі кесте атаулары
    tables = {t.lower() for t in re.findall(r"\b(?:from|join)\s+(\w+)", sql, re.I)}
    if not tables <= ALLOWED:
        raise ValueError(f"Рұқсатсыз кесте: {tables - ALLOWED}")
    if not re.search(r"\blimit\s+\d+", sql, re.I):
        sql += " LIMIT 100"
    return sql


def run_readonly(sql):  # shop_reader рөлімен орындаймыз: ДҚ өзі тек SELECT-ке рұқсат береді
    with connections["readonly"].cursor() as cur:
        cur.execute(sql)
        cols = [d[0] for d in cur.description]
        return cols, cur.fetchmany(100)

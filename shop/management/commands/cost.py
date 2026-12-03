import json

from django.core.management.base import BaseCommand
from django.db import connection

PER_DAY = 500                   # тапсырма бойынша: күніне 500 сұрақ
REPEAT = 0.3                    # қайталанатын сұрақтар үлесі (дәрістегі мысал)
FREE_DB_MB = 1024               # Aiven тегін тарифі: 1 GB
FREE_REDIS = 500_000            # Upstash тегін тарифі: айына 500 000 пәрмен
PRICE_IN, PRICE_OUT = 0.15, 0.60  # $ / 1 млн токен, Groq gpt-oss-120b
PAID_DB = 5                     # ақылы кіші ДҚ тарифі, $/ай (дәрістегі мысал)


class Command(BaseCommand):
    help = "ДҚ көлемі және айлық шығын есебі (measure.json керек)"

    def handle(self, *args, **options):
        with connection.cursor() as cur:
            cur.execute("SELECT pg_database_size(current_database())")
            db_mb = cur.fetchone()[0] / 1024 / 1024
            cur.execute("SELECT relname, pg_size_pretty(pg_total_relation_size(relid)) FROM pg_stat_user_tables "
                        "WHERE relname LIKE 'shop_%' ORDER BY pg_total_relation_size(relid) DESC")
            tables = cur.fetchall()

        m = json.load(open("measure.json"))["no_cache"]
        q_cost = (m["in"] * PRICE_IN + m["out"] * PRICE_OUT) / m["calls"] / 1e6  # бір LLM шақыруы, $
        month = PER_DAY * 30
        llm = month * q_cost
        llm_cached = llm * (1 - REPEAT)
        redis_cmds = month * (1 + (1 - REPEAT))  # әр сұраққа GET, кэште жоқ болса тағы SET

        for name, size in tables:
            self.stdout.write(f"  {name:<16}{size:>10}")
        rows = [
            ("ДҚ көлемі / тегін шек", f"{db_mb:.1f} MB / {FREE_DB_MB} MB = {db_mb / FREE_DB_MB:.1%}"),
            ("Redis пәрмендері / ай", f"{redis_cmds:,.0f} / {FREE_REDIS:,} = {redis_cmds / FREE_REDIS:.1%}"),
            ("1 сұрақ (LLM)", f"{(m['in'] + m['out']) // m['calls']} токен ≈ ${q_cost:.6f}"),
            ("LLM кэшсіз / ай", f"{month:,} × ${q_cost:.6f} = ${llm:.2f}"),
            ("LLM кэшпен / ай", f"${llm_cached:.2f}"),
            ("Кэш үнемі / ай", f"${llm - llm_cached:.2f}"),
            ("Барлығы (тегін ДҚ)", f"${llm_cached:.2f}"),
            ("Барлығы (ақылы ДҚ)", f"${llm_cached + PAID_DB:.2f}"),
        ]
        for name, value in rows:
            self.stdout.write(f"{name:<24}{value}")

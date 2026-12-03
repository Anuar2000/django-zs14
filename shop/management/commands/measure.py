import json
import time

from django.core.management.base import BaseCommand

from shop.cache import cache_key, cached_answer, r
from shop.guard import run_readonly
from shop.llm import STATS, ask_sql

QUESTIONS = [
    "Клиенттер саны қанша?",
    "Ең қымбат 3 тауардың атауы мен бағасы",
    "Өткен айдағы түсім қанша?",
    "Әр қаладағы орташа чек (төленген тапсырыстар бойынша)",
    "Әр айдағы бас тартылған тапсырыстар саны",
]
REPEATS = [
    "клиенттер  саны ҚАНША?",  # регистр мен бос орын басқа — кілт бәрібір бірдей
    "Ең қымбат 3 тауардың атауы мен бағасы",
    "өткен айдағы түсім қанша?",
    "Әр қаладағы орташа чек (төленген тапсырыстар бойынша)",
    "Әр айдағы бас тартылған тапсырыстар саны",
]
PAUSE = 8  # Groq тегін тарифінде минутына токен шектеулі; үзіліс уақытқа кірмейді


def run(get_sql):
    STATS.update({"calls": 0, "in": 0, "out": 0})
    times = []
    for q in QUESTIONS + REPEATS:
        t = time.perf_counter()
        run_readonly(get_sql(q))
        times.append(round((time.perf_counter() - t) * 1000))
        time.sleep(PAUSE)
    return times, dict(STATS)


def avg(xs):
    return round(sum(xs) / len(xs))


class Command(BaseCommand):
    help = "10 сұрақ (5-еуі қайталанатын): кэшсіз және кэшпен уақыт пен LLM шақыру саны"

    def handle(self, *args, **options):
        no_cache, s1 = run(ask_sql)

        r.delete(*[cache_key(q) for q in QUESTIONS])  # кэшті тазалап, басынан бастаймыз
        hits = []

        def from_cache(q):
            sql, hit = cached_answer(q)
            hits.append(hit)
            return sql

        cache, s2 = run(from_cache)

        self.stdout.write(f"{'№':<3}{'Сұрақ':<42}{'Кэшсіз':>8}{'Кэшпен':>8}  Жауап")
        for i, q in enumerate(QUESTIONS + REPEATS):
            src = "кэштен" if hits[i] else "LLM"
            self.stdout.write(f"{i + 1:<3}{q[:40]:<42}{no_cache[i]:>8}{cache[i]:>8}  {src}")
        self.stdout.write("")
        self.stdout.write(f"{'Орташа уақыт, мс (10 сұрақ)':<45}{avg(no_cache):>8}{avg(cache):>8}")
        self.stdout.write(f"{'Орташа уақыт, мс (қайталанған 5)':<45}{avg(no_cache[5:]):>8}{avg(cache[5:]):>8}")
        self.stdout.write(f"{'LLM шақыру саны':<45}{s1['calls']:>8}{s2['calls']:>8}")
        self.stdout.write(f"{'Токендер (кіріс + шығыс)':<45}{s1['in'] + s1['out']:>8}{s2['in'] + s2['out']:>8}")
        json.dump({"no_cache": s1, "cache": s2}, open("measure.json", "w"), indent=2)  # cost командасы оқиды

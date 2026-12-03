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
        times.append((time.perf_counter() - t) * 1000)
        time.sleep(PAUSE)
    return {"ms": round(sum(times) / len(times)), "calls": STATS["calls"],
            "in": STATS["in"], "out": STATS["out"]}


class Command(BaseCommand):
    help = "10 сұрақ (5-еуі қайталанатын): кэшсіз және кэшпен уақыт пен LLM шақыру саны"

    def handle(self, *args, **options):
        no_cache = run(ask_sql)
        r.delete(*[cache_key(q) for q in QUESTIONS])  # кэшті тазалап, басынан бастаймыз
        cache = run(lambda q: cached_answer(q)[0])

        self.stdout.write(f"{'':<28}{'Кэшсіз':>10}{'Кэшпен':>10}")
        self.stdout.write(f"{'Орташа уақыт, мс':<28}{no_cache['ms']:>10}{cache['ms']:>10}")
        self.stdout.write(f"{'LLM шақыру саны':<28}{no_cache['calls']:>10}{cache['calls']:>10}")
        for name, k in [("Кіріс токендер", "in"), ("Шығыс токендер", "out")]:
            self.stdout.write(f"{name:<28}{no_cache[k]:>10}{cache[k]:>10}")
        json.dump({"no_cache": no_cache, "cache": cache}, open("measure.json", "w"), indent=2)  # cost командасы оқиды

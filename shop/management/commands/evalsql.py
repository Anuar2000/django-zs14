import json
from collections import Counter

from django.core.management.base import BaseCommand

from shop.guard import run_readonly
from shop.llm import ask_sql


class Command(BaseCommand):
    help = "golden.json бойынша LLM дәлдігін өлшейді"

    def add_arguments(self, parser):
        parser.add_argument("--variant", type=int, default=2)  # 1: тек схема, 2: схема + ережелер + мысалдар

    def handle(self, *args, **options):
        variant = options["variant"]
        tests = json.load(open("golden.json", encoding="utf-8"))
        ok = 0
        # Әр сұрақ: LLM SQL-і мен эталон SQL нәтижелерін салыстырамыз
        for i, t in enumerate(tests, 1):
            sql = ""
            try:
                sql = ask_sql(t["q"], variant=variant)
                _, a = run_readonly(sql)
                _, b = run_readonly(t["sql"])
                good = Counter(a) == Counter(b)  # жолдар ретсіз салыстырылады
                note = sql
            except Exception as e:
                good = False
                note = f"ҚАТЕ: {e} | {sql}"
            ok += good
            self.stdout.write(f"{i}. {'✓' if good else '✗'} {t['q']}\n   {note}")
        self.stdout.write(f"{variant}-нұсқа. Дәлдік: {ok}/{len(tests)}")

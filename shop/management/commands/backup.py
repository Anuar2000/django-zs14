import os
import subprocess
from datetime import date
from pathlib import Path

import psycopg
from django.core.management.base import BaseCommand
from django.db import connection

TABLES = ["shop_customer", "shop_product", "shop_order", "shop_orderitem"]


class Command(BaseCommand):
    help = "pg_dump көшірмесі → тест ДҚ-ға pg_restore → жолдар санын салыстыру"

    def handle(self, *args, **options):
        pg = Path(os.environ["PG_BIN"])  # pg_dump.exe жатқан папка
        test_url = os.environ["TEST_DATABASE_URL"]
        out = Path("backups") / f"shop_{date.today()}.dump"
        out.parent.mkdir(exist_ok=True)

        subprocess.run([pg / "pg_dump", os.environ["DATABASE_URL"], "-Fc", "--no-owner", "-f", out], check=True)
        self.stdout.write(f"Көшірме: {out} ({out.stat().st_size // 1024} KB)")
        subprocess.run([pg / "pg_restore", "-d", test_url, "--no-owner", "--no-privileges",
                        "--clean", "--if-exists", out], check=True)  # --clean: тест ДҚ-ны алдымен тазалайды
        self.stdout.write("Қалпына келтірілді: тест ДҚ")

        self.stdout.write(f"{'Кесте':<16}{'Бұлт':>8}{'Тест ДҚ':>10}")
        with connection.cursor() as a, psycopg.connect(test_url) as t:
            for table in TABLES:
                a.execute(f"SELECT COUNT(*) FROM {table}")
                n1 = a.fetchone()[0]
                n2 = t.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0]
                self.stdout.write(f"{table:<16}{n1:>8}{n2:>10}  {'✓' if n1 == n2 else '✗'}")

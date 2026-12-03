import os

import dj_database_url
from django.core.management.base import BaseCommand
from django.db import connection

TABLES = "shop_customer, shop_product, shop_order, shop_orderitem"  # LLM көре алатын кестелер ғана


class Command(BaseCommand):
    help = "shop_reader рөлін жасайды: тек SELECT, сұраныс 5 секундтан аспайды"

    def handle(self, *args, **options):
        ro = dj_database_url.parse(os.environ["READONLY_DATABASE_URL"])  # аты мен пароль .env-тен, кодта жоқ
        user = ro["USER"]
        with connection.cursor() as cur:
            cur.execute("SELECT 1 FROM pg_roles WHERE rolname = %s", [user])
            if cur.fetchone() is None:
                cur.execute(f"CREATE ROLE {user} LOGIN PASSWORD %s", [ro["PASSWORD"]])
            cur.execute(f"GRANT USAGE ON SCHEMA public TO {user}")
            cur.execute(f"GRANT SELECT ON {TABLES} TO {user}")
            cur.execute(f"ALTER ROLE {user} SET statement_timeout = '5s'")  # ұзақ сұраныс ДҚ-ны «қатырмайды»
        self.stdout.write(f"Дайын: {user} → SELECT ON {TABLES}, statement_timeout = 5s")

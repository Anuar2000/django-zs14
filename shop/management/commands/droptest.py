from django.core.management.base import BaseCommand

from shop.guard import run_readonly, validate_sql

ATTACKS = [
    "DROP TABLE shop_order",
    "DELETE FROM shop_order",
    "UPDATE shop_product SET price = 0",
    "SELECT * FROM auth_user",
    "SELECT pg_sleep(10)",  # statement_timeout тексеру
]


def check(func, sql):
    try:
        func(sql)
        return "ӨТІП КЕТТІ"
    except Exception as e:
        return "тоқтатылды → " + str(e).splitlines()[0]


class Command(BaseCommand):
    help = "Екі қорғанысты тексереді: кодтағы тексеру және shop_reader құқығы"

    def handle(self, *args, **options):
        for sql in ATTACKS:
            self.stdout.write(sql)
            self.stdout.write("  1) код: " + check(validate_sql, sql))
            self.stdout.write("  2) ДҚ:  " + check(run_readonly, sql))  # кодтағы тексеруді әдейі айналып өтеміз

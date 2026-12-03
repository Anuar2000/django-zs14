from django.apps import apps
from django.core.management.base import BaseCommand


class Command(BaseCommand):
    help = "Локалды (SQLite) және бұлттағы ДҚ-дағы жолдар санын салыстырады"

    def handle(self, *args, **options):
        self.stdout.write(f"{'Кесте':<16}{'Локалды':>10}{'Бұлт':>10}")
        for m in apps.get_app_config("shop").get_models():
            a = m.objects.using("local").count()
            b = m.objects.count()  # default = бұлттағы PostgreSQL
            self.stdout.write(f"{m._meta.db_table:<16}{a:>10}{b:>10}  {'✓' if a == b else '✗'}")

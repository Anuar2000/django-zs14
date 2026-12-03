import random
from datetime import timedelta
from decimal import Decimal

from django.core.management.base import BaseCommand
from django.utils import timezone

from shop.models import Customer, Product, Order, OrderItem

CITIES = ["Алматы", "Астана", "Шымкент", "Қарағанды", "Ақтөбе"]
FIRST_NAMES = ["Әнуар", "Айгерім", "Нұрлан", "Дана", "Ерлан", "Аружан", "Бекзат",
               "Мадина", "Асхат", "Жанар"]
LAST_NAMES = ["Сейітов", "Омарова", "Ахметов", "Қасымова", "Жұмабаев"]

# (атауы, санаты, бағасы теңгемен)
PRODUCTS = [
    ("Ноутбук", "Компьютер", 350000), ("Монитор", "Компьютер", 90000),
    ("Тінтуір", "Аксессуар", 5000), ("Пернетақта", "Аксессуар", 12000),
    ("USB кабель", "Аксессуар", 2000), ("Құлаққап", "Аудио", 15000),
    ("Колонка", "Аудио", 25000), ("Микрофон", "Аудио", 30000),
    ("Смартфон", "Телефон", 200000), ("Планшет", "Телефон", 150000),
    ("Зарядтағыш", "Телефон", 6000), ("Қорғаныс әйнегі", "Телефон", 3000),
    ("Флешка 64 ГБ", "Жад", 4000), ("SSD 1 ТБ", "Жад", 40000),
    ("Сыртқы диск", "Жад", 35000), ("Веб-камера", "Компьютер", 18000),
    ("Принтер", "Кеңсе", 80000), ("Қағаз A4", "Кеңсе", 3000),
    ("Картридж", "Кеңсе", 15000), ("Үстел шамы", "Кеңсе", 9000),
    ("Роутер", "Желі", 20000), ("Wi-Fi адаптер", "Желі", 7000),
    ("Желі кабелі", "Желі", 1500), ("Смарт сағат", "Гаджет", 60000),
    ("Фитнес білезік", "Гаджет", 20000), ("Powerbank", "Гаджет", 12000),
    ("Ойын тінтуірі", "Аксессуар", 15000), ("Тінтуір кілемшесі", "Аксессуар", 3000),
    ("Ноутбук сөмкесі", "Аксессуар", 14000), ("Геймпад", "Гаджет", 22000),
]


class Command(BaseCommand):
    help = "50 клиент, 30 тауар, 500 тапсырыс жасайды"

    def handle(self, *args, **options):
        # Әр студентте деректер бірдей болуы үшін
        random.seed(42)

        # 1. Ескі деректерді өшіреміз
        OrderItem.objects.all().delete()
        Order.objects.all().delete()
        Product.objects.all().delete()
        Customer.objects.all().delete()

        # 2. Клиенттер
        customers = []
        for i in range(50):
            name = random.choice(FIRST_NAMES) + " " + random.choice(LAST_NAMES)
            customers.append(Customer(name=name, city=random.choice(CITIES)))
        Customer.objects.bulk_create(customers)
        customers = list(Customer.objects.all())

        # 3. Тауарлар
        products = [Product(name=n, category=c, price=Decimal(p)) for n, c, p in PRODUCTS]
        Product.objects.bulk_create(products)
        products = list(Product.objects.all())

        # 4. Тапсырыстар: соңғы 3 ай (90 күн) ішінде
        now = timezone.now()
        orders = []
        for i in range(500):
            created = now - timedelta(days=random.randint(0, 90), hours=random.randint(0, 23))
            status = random.choices(["new", "paid", "cancelled"], weights=[15, 70, 15])[0]
            orders.append(Order(customer=random.choice(customers), created_at=created,
                                status=status))
        Order.objects.bulk_create(orders)
        orders = list(Order.objects.all())

        # 5. Әр тапсырысқа 1–3 тауар
        items = []
        for order in orders:
            for product in random.sample(products, random.randint(1, 3)):
                items.append(OrderItem(order=order, product=product,
                                       quantity=random.randint(1, 5), price=product.price))
        OrderItem.objects.bulk_create(items)

        self.stdout.write(f"Дайын: {len(customers)} клиент, {len(products)} тауар, "
                          f"{len(orders)} тапсырыс, {len(items)} тауар жолы")

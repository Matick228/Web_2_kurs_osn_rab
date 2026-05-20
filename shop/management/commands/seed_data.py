from django.contrib.auth.models import User
from django.core.management.base import BaseCommand

from shop.models import (
    Brand,
    Category,
    Customer,
    Product,
    ProductTag,
    Specification,
    Supplier,
    Tag,
)


class Command(BaseCommand):
    help = "Заполняет базу тестовыми данными"

    def handle(self, *args, **kwargs):
        self.stdout.write("Заполняем базу данными...")

        # ── Категории ──────────────────────────────────────────────────────
        categories = {}
        for name, slug in [
            ("Наушники", "naushniki"),
            ("Колонки", "kolonki"),
            ("Микрофоны", "mikrofony"),
            ("Аксессуары", "aksessuary"),
        ]:
            obj, created = Category.objects.get_or_create(
                slug=slug, defaults={"name": name}
            )
            categories[name] = obj
            if created:
                self.stdout.write(f"  + Категория: {name}")

        # ── Бренды ─────────────────────────────────────────────────────────
        brands = {}
        for name, country in [
            ("Sony", "Япония"),
            ("JBL", "США"),
            ("Rode", "Австралия"),
            ("Sennheiser", "Германия"),
        ]:
            obj, created = Brand.objects.get_or_create(
                name=name, defaults={"country": country}
            )
            brands[name] = obj
            if created:
                self.stdout.write(f"  + Бренд: {name}")

        # ── Теги ───────────────────────────────────────────────────────────
        tags = {}
        for name in [
            "Bluetooth",
            "Hi-Fi",
            "Wireless",
            "Studio",
            "Portable",
            "Noise-Cancel",
        ]:
            obj, created = Tag.objects.get_or_create(name=name)
            tags[name] = obj
            if created:
                self.stdout.write(f"  + Тег: {name}")

        # ── Товары ─────────────────────────────────────────────────────────
        products_data = [
            {
                "name": "Sony WH-1000XM5",
                "slug": "sony-wh-1000xm5",
                "description": "Флагманские наушники с активным шумоподавлением.",
                "price": 19990,
                "stock": 8,
                "category": categories["Наушники"],
                "brand": brands["Sony"],
                "tags": ["Bluetooth", "Noise-Cancel", "Wireless"],
                "specs": [
                    ("Тип", "Накладные"),
                    ("Импеданс", "48 Ом"),
                    ("Автономность", "30 ч"),
                ],
            },
            {
                "name": "Sennheiser HD 560S",
                "slug": "sennheiser-hd-560s",
                "description": "Открытые мониторные наушники для студийной работы.",
                "price": 12500,
                "stock": 5,
                "category": categories["Наушники"],
                "brand": brands["Sennheiser"],
                "tags": ["Hi-Fi", "Studio"],
                "specs": [
                    ("Тип", "Открытые"),
                    ("Импеданс", "120 Ом"),
                    ("Вес", "240 г"),
                ],
            },
            {
                "name": "JBL Charge 5",
                "slug": "jbl-charge-5",
                "description": "Портативная Bluetooth-колонка с мощным звуком.",
                "price": 9990,
                "stock": 12,
                "category": categories["Колонки"],
                "brand": brands["JBL"],
                "tags": ["Bluetooth", "Portable", "Wireless"],
                "specs": [
                    ("Мощность", "30 Вт"),
                    ("Автономность", "20 ч"),
                    ("Защита", "IP67"),
                ],
            },
            {
                "name": "Rode NT-USB Mini",
                "slug": "rode-nt-usb-mini",
                "description": "Компактный USB-микрофон для подкастов и стриминга.",
                "price": 8990,
                "stock": 6,
                "category": categories["Микрофоны"],
                "brand": brands["Rode"],
                "tags": ["Studio", "Portable"],
                "specs": [
                    ("Подключение", "USB-C"),
                    ("Диаграмма", "Кардиоида"),
                    ("Вес", "85 г"),
                ],
            },
            {
                "name": "Sony WF-1000XM4",
                "slug": "sony-wf-1000xm4",
                "description": "Беспроводные TWS-наушники с шумоподавлением.",
                "price": 14990,
                "stock": 10,
                "category": categories["Наушники"],
                "brand": brands["Sony"],
                "tags": ["Bluetooth", "Wireless", "Noise-Cancel"],
                "specs": [
                    ("Тип", "Вставные"),
                    ("Автономность", "8 ч"),
                    ("Кейс", "+16 ч"),
                ],
            },
            {
                "name": "Кабель 3.5мм — 6.3мм",
                "slug": "kabel-35-63",
                "description": "Переходник для подключения наушников к усилителю.",
                "price": 590,
                "stock": 30,
                "category": categories["Аксессуары"],
                "brand": brands["Sony"],
                "tags": [],
                "specs": [("Длина", "1.5 м"), ("Разъёмы", "3.5 мм / 6.3 мм")],
            },
        ]

        for data in products_data:
            product, created = Product.objects.get_or_create(
                slug=data["slug"],
                defaults={
                    "name": data["name"],
                    "description": data["description"],
                    "price": data["price"],
                    "stock": data["stock"],
                    "available": True,
                    "category": data["category"],
                    "brand": data["brand"],
                },
            )
            if created:
                self.stdout.write(f"  + Товар: {data['name']}")
                # Добавляем теги через through-модель
                for tag_name in data["tags"]:
                    ProductTag.objects.get_or_create(
                        product=product, tag=tags[tag_name]
                    )
                # Добавляем характеристики
                for spec_name, spec_value in data["specs"]:
                    Specification.objects.get_or_create(
                        product=product, name=spec_name, defaults={"value": spec_value}
                    )

        # ── Поставщики ─────────────────────────────────────────────────────
        suppliers_data = [
            ("ТехноИмпорт", "import@techno.ru", "+7 495 111-22-33"),
            ("АудиоСклад", "info@audiosklad.ru", "+7 812 444-55-66"),
            ("МегаДистриб", "sales@megadist.ru", "+7 800 777-88-99"),
        ]
        for name, email, phone in suppliers_data:
            obj, created = Supplier.objects.get_or_create(
                name=name, defaults={"contact_email": email, "phone": phone}
            )
            if created:
                self.stdout.write(f"  + Поставщик: {name}")

        # ── Пользователи и покупатели ───────────────────────────────────────
        users_data = [
            ("admin", "admin", True, True),
            ("user", "user", False, False),
            ("povar", "povar", False, True),
        ]
        for username, password, is_superuser, is_staff in users_data:
            if not User.objects.filter(username=username).exists():
                User.objects.create_user(
                    username=username,
                    password=password,
                    is_superuser=is_superuser,
                    is_staff=is_staff,
                )
                self.stdout.write(f"  + Пользователь: {username}")

        # Покупатели для обычных пользователей
        for username in ["user", "povar"]:
            user = User.objects.filter(username=username).first()
            if user:
                customer, created = Customer.objects.get_or_create(
                    user=user,
                    defaults={"phone": "+7 900 000-00-00", "address": "Москва"},
                )
                if created:
                    self.stdout.write(f"  + Покупатель: {username}")

        self.stdout.write(self.style.SUCCESS("\nГотово! База заполнена."))

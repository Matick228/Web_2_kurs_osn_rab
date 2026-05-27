import random
from decimal import Decimal

from django.contrib.auth.models import User
from django.core.management.base import BaseCommand
from django.utils import timezone

from shop.models import (
    Brand,
    Category,
    Customer,
    Order,
    OrderItem,
    Payment,
    Product,
    ProductTag,
    Review,
    Specification,
    Supplier,
    Tag,
)


class Command(BaseCommand):
    help = "Заполняет базу тестовыми данными (минимум 10 записей в каждой таблице)"

    def handle(self, *args, **kwargs):
        self.stdout.write("Заполняем базу данными...")

        # ── Категории (10 штук) ────────────────────────────────────────────
        categories_data = [
            ("Наушники", "naushniki"),
            ("Колонки", "kolonki"),
            ("Микрофоны", "mikrofony"),
            ("Аксессуары", "aksessuary"),
            ("Усилители", "usiliteli"),
            ("Звуковые карты", "zvukovye-karty"),
            ("DJ-оборудование", "dj-oborudovanie"),
            ("Студийный монитор", "studijnyj-monitor"),
            ("Кабели и переходники", "kabeli"),
            ("Стойки и крепления", "stojki"),
        ]
        categories = {}
        for name, slug in categories_data:
            obj, created = Category.objects.get_or_create(
                slug=slug, defaults={"name": name}
            )
            categories[name] = obj
            if created:
                self.stdout.write(f"  + Категория: {name}")

        # ── Бренды (12 штук) ───────────────────────────────────────────────
        brands_data = [
            ("Sony", "Япония"),
            ("JBL", "США"),
            ("Rode", "Австралия"),
            ("Sennheiser", "Германия"),
            ("Audio-Technica", "Япония"),
            ("Beyerdynamic", "Германия"),
            ("AKG", "Австрия"),
            ("Shure", "США"),
            ("Focusrite", "Великобритания"),
            ("Yamaha", "Япония"),
            ("Pioneer DJ", "Япония"),
            ("Behringer", "Германия"),
        ]
        brands = {}
        for name, country in brands_data:
            obj, created = Brand.objects.get_or_create(
                name=name, defaults={"country": country}
            )
            brands[name] = obj
            if created:
                self.stdout.write(f"  + Бренд: {name}")

        # ── Теги (12 штук) ─────────────────────────────────────────────────
        tags_data = [
            "Bluetooth",
            "Hi-Fi",
            "Wireless",
            "Studio",
            "Portable",
            "Noise-Cancel",
            "USB",
            "Over-Ear",
            "In-Ear",
            "Open-Back",
            "Closed-Back",
            "Hi-Res",
        ]
        tags = {}
        for name in tags_data:
            obj, created = Tag.objects.get_or_create(name=name)
            tags[name] = obj
            if created:
                self.stdout.write(f"  + Тег: {name}")

        # ── Товары (12 штук) ───────────────────────────────────────────────
        products_data = [
            {
                "name": "Sony WH-1000XM5",
                "slug": "sony-wh-1000xm5",
                "description": "Флагманские накладные наушники Sony с лучшим в классе активным шумоподавлением, 30 часов автономной работы и поддержкой LDAC.",
                "price": 19990,
                "stock": 8,
                "category": "Наушники",
                "brand": "Sony",
                "tags": ["Bluetooth", "Noise-Cancel", "Wireless", "Over-Ear"],
                "specs": [
                    ("Тип", "Накладные"),
                    ("Импеданс", "48 Ом"),
                    ("Автономность", "30 ч"),
                    ("Кодеки", "LDAC, AAC, SBC"),
                ],
            },
            {
                "name": "Sennheiser HD 560S",
                "slug": "sennheiser-hd-560s",
                "description": "Открытые мониторные наушники для аналитического прослушивания. Широкая сцена и нейтральный АЧХ.",
                "price": 12500,
                "stock": 5,
                "category": "Наушники",
                "brand": "Sennheiser",
                "tags": ["Hi-Fi", "Studio", "Open-Back", "Over-Ear"],
                "specs": [
                    ("Тип", "Открытые"),
                    ("Импеданс", "120 Ом"),
                    ("Вес", "240 г"),
                    ("Чувствительность", "110 дБ"),
                ],
            },
            {
                "name": "JBL Charge 5",
                "slug": "jbl-charge-5",
                "description": "Портативная Bluetooth-колонка с мощным звуком, PowerBank функцией и защитой IP67.",
                "price": 9990,
                "stock": 12,
                "category": "Колонки",
                "brand": "JBL",
                "tags": ["Bluetooth", "Portable", "Wireless"],
                "specs": [
                    ("Мощность", "30 Вт"),
                    ("Автономность", "20 ч"),
                    ("Защита", "IP67"),
                    ("Зарядка", "USB-C"),
                ],
            },
            {
                "name": "Rode NT-USB Mini",
                "slug": "rode-nt-usb-mini",
                "description": "Компактный USB-микрофон для подкастов, стриминга и удалённой работы.",
                "price": 8990,
                "stock": 6,
                "category": "Микрофоны",
                "brand": "Rode",
                "tags": ["Studio", "Portable", "USB"],
                "specs": [
                    ("Подключение", "USB-C"),
                    ("Диаграмма", "Кардиоида"),
                    ("Вес", "85 г"),
                    ("Частотный диапазон", "20–20000 Гц"),
                ],
            },
            {
                "name": "Sony WF-1000XM4",
                "slug": "sony-wf-1000xm4",
                "description": "Беспроводные TWS-наушники с индустриальным шумоподавлением и поддержкой Hi-Res Wireless.",
                "price": 14990,
                "stock": 10,
                "category": "Наушники",
                "brand": "Sony",
                "tags": ["Bluetooth", "Wireless", "Noise-Cancel", "In-Ear", "Hi-Res"],
                "specs": [
                    ("Тип", "Вставные"),
                    ("Автономность", "8 ч"),
                    ("Кейс", "+16 ч"),
                    ("Кодеки", "LDAC, AAC"),
                ],
            },
            {
                "name": "Audio-Technica ATH-M50x",
                "slug": "ath-m50x",
                "description": "Профессиональные студийные наушники с закрытым акустическим оформлением. Стандарт индустрии.",
                "price": 11900,
                "stock": 15,
                "category": "Наушники",
                "brand": "Audio-Technica",
                "tags": ["Studio", "Closed-Back", "Over-Ear", "Hi-Fi"],
                "specs": [
                    ("Тип", "Закрытые"),
                    ("Импеданс", "38 Ом"),
                    ("Вес", "285 г"),
                    ("Кабель", "Съёмный"),
                ],
            },
            {
                "name": "Beyerdynamic DT 990 Pro",
                "slug": "beyerdynamic-dt990pro",
                "description": "Открытые студийные наушники с широкой звуковой сценой. Любимый инструмент звукорежиссёров.",
                "price": 13500,
                "stock": 7,
                "category": "Наушники",
                "brand": "Beyerdynamic",
                "tags": ["Studio", "Open-Back", "Over-Ear", "Hi-Fi"],
                "specs": [
                    ("Тип", "Открытые"),
                    ("Импеданс", "250 Ом"),
                    ("Вес", "250 г"),
                    ("АЧХ", "5–35000 Гц"),
                ],
            },
            {
                "name": "Shure SM7B",
                "slug": "shure-sm7b",
                "description": "Легендарный динамический микрофон. Используется профессиональными подкастерами и вокалистами по всему миру.",
                "price": 24900,
                "stock": 4,
                "category": "Микрофоны",
                "brand": "Shure",
                "tags": ["Studio", "USB"],
                "specs": [
                    ("Тип", "Динамический"),
                    ("Диаграмма", "Кардиоида"),
                    ("Подключение", "XLR"),
                    ("Вес", "765 г"),
                ],
            },
            {
                "name": "Focusrite Scarlett 2i2",
                "slug": "focusrite-scarlett-2i2",
                "description": "USB аудиоинтерфейс для домашней студии. 2 входа, 2 выхода, низкая латентность.",
                "price": 12800,
                "stock": 9,
                "category": "Звуковые карты",
                "brand": "Focusrite",
                "tags": ["Studio", "USB"],
                "specs": [
                    ("Входы", "2x XLR/Jack"),
                    ("Выходы", "2x Jack"),
                    ("Разрядность", "24 бит / 192 кГц"),
                    ("Шина", "USB-C"),
                ],
            },
            {
                "name": "Yamaha HS5",
                "slug": "yamaha-hs5",
                "description": "Активный студийный монитор с плоским АЧХ для профессионального сведения.",
                "price": 18500,
                "stock": 6,
                "category": "Студийный монитор",
                "brand": "Yamaha",
                "tags": ["Studio", "Hi-Fi"],
                "specs": [
                    ("Мощность", "70 Вт"),
                    ("НЧ-динамик", '5"'),
                    ("ВЧ-твитер", '1"'),
                    ("АЧХ", "54 Гц – 30 кГц"),
                ],
            },
            {
                "name": "Pioneer DJ HDJ-X10",
                "slug": "pioneer-dj-hdj-x10",
                "description": "Флагманские DJ-наушники с превосходной изоляцией и складной конструкцией.",
                "price": 21900,
                "stock": 3,
                "category": "DJ-оборудование",
                "brand": "Pioneer DJ",
                "tags": ["Closed-Back", "Over-Ear", "Hi-Fi"],
                "specs": [
                    ("Импеданс", "32 Ом"),
                    ("Чувствительность", "107 дБ"),
                    ("Вес", "298 г"),
                    ("Кабель", "Спиральный 1,2–3 м"),
                ],
            },
            {
                "name": "Кабель 3.5мм — 6.3мм",
                "slug": "kabel-35-63",
                "description": "Переходник для подключения наушников к усилителю или микшеру.",
                "price": 590,
                "stock": 30,
                "category": "Кабели и переходники",
                "brand": "Behringer",
                "tags": ["Portable"],
                "specs": [("Длина", "1.5 м"), ("Разъёмы", "3.5 мм / 6.3 мм")],
            },
        ]

        products = {}
        for data in products_data:
            product, created = Product.objects.get_or_create(
                slug=data["slug"],
                defaults={
                    "name": data["name"],
                    "description": data["description"],
                    "price": Decimal(str(data["price"])),
                    "stock": data["stock"],
                    "available": True,
                    "category": categories.get(data["category"]),
                    "brand": brands.get(data["brand"]),
                },
            )
            products[data["slug"]] = product
            if created:
                self.stdout.write(f"  + Товар: {data['name']}")
                for tag_name in data["tags"]:
                    if tag_name in tags:
                        ProductTag.objects.get_or_create(
                            product=product, tag=tags[tag_name]
                        )
                for spec_name, spec_value in data["specs"]:
                    Specification.objects.get_or_create(
                        product=product, name=spec_name, defaults={"value": spec_value}
                    )

        # ── Поставщики (10 штук) ───────────────────────────────────────────
        suppliers_data = [
            (
                "ТехноИмпорт",
                "import@techno.ru",
                "+7 495 111-22-33",
                "https://technoimport.ru",
            ),
            (
                "АудиоСклад",
                "info@audiosklad.ru",
                "+7 812 444-55-66",
                "https://audiosklad.ru",
            ),
            (
                "МегаДистриб",
                "sales@megadist.ru",
                "+7 800 777-88-99",
                "https://megadist.ru",
            ),
            (
                "ПроАудио Групп",
                "pro@proaudio.ru",
                "+7 495 222-33-44",
                "https://proaudio.ru",
            ),
            ("Звук Оптом", "opt@zvukoptom.ru", "+7 812 555-66-77", ""),
            (
                "АудиоПрофи",
                "ap@audioprofi.ru",
                "+7 800 888-99-00",
                "https://audioprofi.ru",
            ),
            ("СтудиоТех", "st@studioteh.ru", "+7 495 333-44-55", ""),
            ("ДиджейШоп", "dj@djshop.ru", "+7 812 111-22-33", "https://djshop.ru"),
            ("МузТехника", "info@muzteh.ru", "+7 800 444-55-66", ""),
            (
                "ЭлектроЗвук",
                "ez@electrozvuk.ru",
                "+7 495 999-88-77",
                "https://electrozvuk.ru",
            ),
        ]
        for name, email, phone, website in suppliers_data:
            obj, created = Supplier.objects.get_or_create(
                name=name,
                defaults={"contact_email": email, "phone": phone, "website": website},
            )
            if created:
                self.stdout.write(f"  + Поставщик: {name}")

        # ── Пользователи и покупатели (10+ покупателей) ────────────────────
        users_data = [
            ("admin", "admin123", True, True, "Админ", ""),
            ("ivan_petrov", "pass123", False, False, "Иван Петров", "+7 900 111-11-11"),
            ("maria_s", "pass123", False, False, "Мария Смирнова", "+7 900 222-22-22"),
            ("alex_k", "pass123", False, False, "Алексей Козлов", "+7 900 333-33-33"),
            ("olga_n", "pass123", False, False, "Ольга Николаева", "+7 900 444-44-44"),
            ("dmitry_v", "pass123", False, False, "Дмитрий Волков", "+7 900 555-55-55"),
            ("elena_m", "pass123", False, False, "Елена Морозова", "+7 900 666-66-66"),
            ("sergey_b", "pass123", False, False, "Сергей Борисов", "+7 900 777-77-77"),
            ("anna_t", "pass123", False, False, "Анна Тихонова", "+7 900 888-88-88"),
            ("pavel_z", "pass123", False, False, "Павел Захаров", "+7 900 999-99-99"),
            (
                "natasha_f",
                "pass123",
                False,
                False,
                "Наташа Фёдорова",
                "+7 900 101-01-01",
            ),
            ("user", "user", False, False, "Тестовый Пользователь", "+7 900 000-00-00"),
        ]
        customers = {}
        for username, password, is_super, is_staff, fullname, phone in users_data:
            if not User.objects.filter(username=username).exists():
                parts = fullname.split(" ", 1)
                first = parts[0] if parts else ""
                last = parts[1] if len(parts) > 1 else ""
                u = User.objects.create_user(
                    username=username,
                    password=password,
                    is_superuser=is_super,
                    is_staff=is_staff,
                    first_name=first,
                    last_name=last,
                )
                self.stdout.write(f"  + Пользователь: {username}")
            else:
                u = User.objects.get(username=username)
            if not is_super and phone:
                c, created = Customer.objects.get_or_create(
                    user=u,
                    defaults={"phone": phone, "address": "Москва, ул. Примерная, д.1"},
                )
                customers[username] = c
                if created:
                    self.stdout.write(f"  + Покупатель: {username}")

        # ── Отзывы (10+ штук) ─────────────────────────────────────────────
        reviews_data = [
            (
                "sony-wh-1000xm5",
                "ivan_petrov",
                5,
                "Отличные наушники! Шумодав работает безупречно, звук насыщенный. Уже третью неделю использую каждый день.",
            ),
            (
                "sony-wh-1000xm5",
                "maria_s",
                4,
                "Очень хорошие наушники, но немного давят на уши при долгом использовании.",
            ),
            (
                "sennheiser-hd-560s",
                "alex_k",
                5,
                "Лучшие наушники для мониторинга в этой ценовой категории. Детальный звук, широкая сцена.",
            ),
            (
                "sennheiser-hd-560s",
                "dmitry_v",
                4,
                "Хорошее качество звука, открытая конструкция отлично передаёт воздух.",
            ),
            (
                "jbl-charge-5",
                "olga_n",
                5,
                "Колонка просто огонь! Звук мощный, бас глубокий. Отлично подходит для вечеринок.",
            ),
            (
                "jbl-charge-5",
                "elena_m",
                4,
                "Хорошая колонка, но хотелось бы чуть больше высоких частот.",
            ),
            (
                "rode-nt-usb-mini",
                "sergey_b",
                5,
                "Идеальный микрофон для стриминга. Звук чистый, подключение простое.",
            ),
            (
                "ath-m50x",
                "anna_t",
                5,
                "Классика жанра! Уже 5 лет использую эти наушники для сведения. Надёжные и точные.",
            ),
            (
                "ath-m50x",
                "pavel_z",
                4,
                "Отличные студийные наушники. Единственный минус — немного тяжёлые.",
            ),
            (
                "shure-sm7b",
                "ivan_petrov",
                5,
                "Легендарный микрофон. Голос звучит профессионально, шумов нет совсем.",
            ),
            (
                "beyerdynamic-dt990pro",
                "natasha_f",
                5,
                "Открытые наушники с невероятной сценой. Для классической музыки — идеал.",
            ),
            (
                "focusrite-scarlett-2i2",
                "alex_k",
                4,
                "Отличный аудиоинтерфейс для домашней студии. Простое подключение, низкая латентность.",
            ),
        ]
        for slug, username, rating, comment in reviews_data:
            product = products.get(slug)
            customer = customers.get(username)
            if product and customer:
                if not Review.objects.filter(
                    product=product, customer=customer
                ).exists():
                    Review.objects.create(
                        product=product,
                        customer=customer,
                        rating=rating,
                        comment=comment,
                    )
                    self.stdout.write(f"  + Отзыв: {username} → {slug[:20]}")

        # ── Заказы и позиции (10+ заказов) ────────────────────────────────
        order_statuses = ["new", "processing", "shipped", "delivered", "canceled"]
        payment_methods = ["card", "online", "cash"]

        customer_list = list(customers.values())
        product_list = list(products.values())

        orders_created = 0
        for i, customer in enumerate(customer_list):
            if orders_created >= 12:
                break
            # 1-2 заказа на покупателя
            for j in range(1 if i % 3 == 0 else 2):
                status = order_statuses[(i + j) % len(order_statuses)]
                order, created = Order.objects.get_or_create(
                    customer=customer,
                    status=status,
                    defaults={
                        "total_amount": Decimal("0"),
                        "created_at": timezone.now(),
                    },
                )
                if created:
                    # Добавляем 1-3 позиции
                    total = Decimal("0")
                    selected = product_list[
                        (i * 2 + j) % len(product_list) : (i * 2 + j)
                        % len(product_list)
                        + 2
                    ]
                    for prod in selected:
                        qty = (i % 3) + 1
                        item_price = prod.price
                        OrderItem.objects.get_or_create(
                            order=order,
                            product=prod,
                            defaults={"quantity": qty, "price": item_price},
                        )
                        total += item_price * qty
                    order.total_amount = total
                    order.save()

                    # Оплата для доставленных и отправленных
                    if status in ("delivered", "shipped", "processing"):
                        Payment.objects.get_or_create(
                            order=order,
                            defaults={
                                "amount": total,
                                "method": payment_methods[i % len(payment_methods)],
                            },
                        )
                    orders_created += 1
                    self.stdout.write(
                        f"  + Заказ №{order.id} ({customer.user.username}, {status})"
                    )

        self.stdout.write(self.style.SUCCESS(f"\nГотово! База заполнена."))

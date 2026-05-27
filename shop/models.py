from django.contrib.auth.models import User
from django.db import models
from django.utils.text import slugify

# ─── Менеджер ──────────────────────────────────────────────────────────────


class ProductManager(models.Manager):
    def available(self):
        return self.filter(available=True)


# ─── Вспомогательная функция для авто-slug ─────────────────────────────────


def _unique_slug(model_class, name, current_pk=None):
    """Генерирует уникальный slug из name. Если slug занят — добавляет счётчик."""
    base = slugify(name, allow_unicode=True)
    slug, counter = base, 1
    while model_class.objects.filter(slug=slug).exclude(pk=current_pk).exists():
        slug = f"{base}-{counter}"
        counter += 1
    return slug


# ─── Категория ─────────────────────────────────────────────────────────────


class Category(models.Model):
    name = models.CharField("Название категории", max_length=100, unique=True)
    slug = models.SlugField("URL-идентификатор", max_length=100, unique=True)

    class Meta:
        verbose_name = "Категория"
        verbose_name_plural = "Категории"
        ordering = ["name"]

    def __str__(self):
        return self.name

    # ── Метод save() в модели ──────────────────────────────────────────────
    def save(self, *args, **kwargs):
        """Автоматически генерирует slug из name, если поле не заполнено."""
        if not self.slug:
            self.slug = _unique_slug(Category, self.name, self.pk)
        super().save(*args, **kwargs)


# ─── Бренд ─────────────────────────────────────────────────────────────────


class Brand(models.Model):
    name = models.CharField("Бренд", max_length=100, unique=True)
    country = models.CharField("Страна", max_length=50, blank=True)

    class Meta:
        verbose_name = "Бренд"
        verbose_name_plural = "Бренды"

    def __str__(self):
        return self.name


# ─── Тег ───────────────────────────────────────────────────────────────────


class Tag(models.Model):
    name = models.CharField("Название тега", max_length=50, unique=True)

    class Meta:
        verbose_name = "Тег"
        verbose_name_plural = "Теги"

    def __str__(self):
        return self.name


# ─── Товар ─────────────────────────────────────────────────────────────────


class Product(models.Model):
    name = models.CharField("Название товара", max_length=200)
    slug = models.SlugField("URL-идентификатор", max_length=200, unique=True)
    description = models.TextField("Описание", blank=True)
    price = models.DecimalField("Цена", max_digits=10, decimal_places=2)
    stock = models.PositiveIntegerField("Остаток на складе", default=0)
    available = models.BooleanField("Доступен к заказу", default=True)
    category = models.ForeignKey(
        Category,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="products",
        verbose_name="Категория",
    )
    brand = models.ForeignKey(
        Brand,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="products",
        verbose_name="Бренд",
    )
    # ── ManyToManyField с параметром through ──────────────────────────────
    tags = models.ManyToManyField(
        Tag,
        through="ProductTag",
        through_fields=("product", "tag"),  # явно указываем поля связи
        blank=True,
        verbose_name="Теги",
    )
    created_at = models.DateTimeField("Дата добавления", auto_now_add=True)
    updated_at = models.DateTimeField("Дата обновления", auto_now=True)

    objects = ProductManager()

    class Meta:
        verbose_name = "Товар"
        verbose_name_plural = "Товары"
        ordering = ["-created_at"]

    def __str__(self):
        return self.name

    # ── Метод save() в модели ──────────────────────────────────────────────
    def save(self, *args, **kwargs):
        """Автоматически генерирует slug из name, если поле не заполнено."""
        if not self.slug:
            self.slug = _unique_slug(Product, self.name, self.pk)
        super().save(*args, **kwargs)

    @property
    def in_stock_display(self):
        return self.stock > 0


# ─── Промежуточная таблица M2M (through) ───────────────────────────────────


class ProductTag(models.Model):
    """
    Явная промежуточная модель для ManyToManyField Product.tags.
    Позволяет хранить дополнительные данные о связи (дата добавления тега).
    Используется через параметр through= в Product.tags.
    """

    product = models.ForeignKey(
        Product,
        on_delete=models.CASCADE,
        related_name="product_tags",
        verbose_name="Товар",
    )
    tag = models.ForeignKey(
        Tag,
        on_delete=models.CASCADE,
        related_name="product_tags",
        verbose_name="Тег",
    )
    added_at = models.DateTimeField("Дата добавления тега", auto_now_add=True)

    class Meta:
        verbose_name = "Тег товара"
        verbose_name_plural = "Теги товаров"
        unique_together = ("product", "tag")

    def __str__(self):
        return f"{self.tag.name} → {self.product.name}"


# ─── Изображение товара ────────────────────────────────────────────────────


class ProductImage(models.Model):
    product = models.ForeignKey(
        Product, on_delete=models.CASCADE, related_name="images", verbose_name="Товар"
    )
    image = models.ImageField("Изображение", upload_to="products/%Y/%m/%d/")
    alt = models.CharField("Альтернативный текст", max_length=100, blank=True)

    class Meta:
        verbose_name = "Фото товара"
        verbose_name_plural = "Фото товаров"

    def __str__(self):
        return f"Фото: {self.product.name}"


# ─── Характеристика товара ─────────────────────────────────────────────────


class Specification(models.Model):
    product = models.ForeignKey(
        Product,
        on_delete=models.CASCADE,
        related_name="specifications",
        verbose_name="Товар",
    )
    name = models.CharField("Характеристика", max_length=100)
    value = models.CharField("Значение", max_length=200)

    class Meta:
        verbose_name = "Характеристика товара"
        verbose_name_plural = "Характеристики товаров"

    def __str__(self):
        return f"{self.name}: {self.value} (для {self.product.name})"


# ─── Покупатель ────────────────────────────────────────────────────────────


class Customer(models.Model):
    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        related_name="customer",
        verbose_name="Пользователь",
    )
    phone = models.CharField("Телефон", max_length=20, blank=True)
    address = models.TextField("Адрес доставки", blank=True)

    class Meta:
        verbose_name = "Покупатель"
        verbose_name_plural = "Покупатели"

    def __str__(self):
        return f"Покупатель: {self.user.username}"


# ─── Заказ ─────────────────────────────────────────────────────────────────


class Order(models.Model):
    STATUS_CHOICES = [
        ("new", "Новый"),
        ("processing", "В обработке"),
        ("shipped", "Отправлен"),
        ("delivered", "Доставлен"),
        ("canceled", "Отменён"),
    ]
    customer = models.ForeignKey(
        Customer,
        on_delete=models.SET_NULL,
        null=True,
        related_name="orders",
        verbose_name="Покупатель",
    )
    created_at = models.DateTimeField("Дата создания", auto_now_add=True)
    updated_at = models.DateTimeField("Дата обновления", auto_now=True)
    status = models.CharField(
        "Статус заказа", max_length=20, choices=STATUS_CHOICES, default="new"
    )
    total_amount = models.DecimalField(
        "Сумма заказа", max_digits=10, decimal_places=2, default=0.00
    )

    class Meta:
        verbose_name = "Заказ"
        verbose_name_plural = "Заказы"
        ordering = ["-created_at"]

    def __str__(self):
        return f"Заказ №{self.id} ({self.customer})"

    def is_paid(self):
        return hasattr(self, "payment")


# ─── Позиция заказа ────────────────────────────────────────────────────────


class OrderItem(models.Model):
    order = models.ForeignKey(
        Order, on_delete=models.CASCADE, related_name="items", verbose_name="Заказ"
    )
    product = models.ForeignKey(
        Product,
        on_delete=models.SET_NULL,
        null=True,
        related_name="order_items",
        verbose_name="Товар",
    )
    quantity = models.PositiveIntegerField("Количество", default=1)
    price = models.DecimalField("Цена за единицу", max_digits=10, decimal_places=2)

    class Meta:
        verbose_name = "Позиция заказа"
        verbose_name_plural = "Позиции заказов"

    def __str__(self):
        return f"{self.product.name} x {self.quantity}"


# ─── Оплата ────────────────────────────────────────────────────────────────


class Payment(models.Model):
    METHOD_CHOICES = [
        ("card", "Банковская карта"),
        ("cash", "Наличные"),
        ("online", "Онлайн-платёж"),
    ]
    order = models.OneToOneField(
        Order, on_delete=models.CASCADE, related_name="payment", verbose_name="Заказ"
    )
    amount = models.DecimalField("Сумма оплаты", max_digits=10, decimal_places=2)
    method = models.CharField(
        "Способ оплаты", max_length=20, choices=METHOD_CHOICES, default="card"
    )
    paid_at = models.DateTimeField("Дата оплаты", auto_now_add=True)

    class Meta:
        verbose_name = "Оплата"
        verbose_name_plural = "Оплаты"

    def __str__(self):
        return f"Оплата заказа №{self.order.id}"


# ─── Отзыв ─────────────────────────────────────────────────────────────────


class Review(models.Model):
    product = models.ForeignKey(
        Product, on_delete=models.CASCADE, related_name="reviews", verbose_name="Товар"
    )
    customer = models.ForeignKey(
        Customer,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="reviews",
        verbose_name="Покупатель",
    )
    rating = models.PositiveSmallIntegerField(
        "Оценка", choices=[(i, str(i)) for i in range(1, 6)]
    )
    comment = models.TextField("Отзыв", blank=True)
    created_at = models.DateTimeField("Дата отзыва", auto_now_add=True)

    class Meta:
        verbose_name = "Отзыв"
        verbose_name_plural = "Отзывы"
        ordering = ["-created_at"]

    def __str__(self):
        return f"Отзыв на {self.product.name} ({self.rating}/5)"


# ─── Поставщик ─────────────────────────────────────────────────────────────


class Supplier(models.Model):
    name = models.CharField("Название поставщика", max_length=200)
    contact_email = models.EmailField("Email", blank=True)
    phone = models.CharField("Телефон", max_length=20, blank=True)
    # ── URLField: сайт поставщика ─────────────────────────────────────────
    website = models.URLField("Сайт поставщика", blank=True)
    # ── FileField: договор/документ поставщика ────────────────────────────
    document = models.FileField(
        "Договор / документ",
        upload_to="suppliers/docs/%Y/",
        blank=True,
    )

    class Meta:
        verbose_name = "Поставщик"
        verbose_name_plural = "Поставщики"

    def __str__(self):
        return self.name

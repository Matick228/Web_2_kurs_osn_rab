import io
import os

from django.contrib import admin
from django.http import HttpResponse
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import cm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas

from .models import (
    Brand,
    Category,
    Customer,
    Order,
    OrderItem,
    Payment,
    Product,
    ProductImage,
    ProductTag,
    Review,
    Specification,
    Supplier,
    Tag,
)

# ─── Регистрация шрифта с кириллицей (DejaVuSans) ──────────────────────────

_FONT_PATHS = [
    "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    "/usr/share/fonts/dejavu/DejaVuSans.ttf",
    "/usr/share/fonts/truetype/ttf-dejavu/DejaVuSans.ttf",
]
_FONT_NAME = "DejaVuSans"

for _path in _FONT_PATHS:
    if os.path.exists(_path):
        pdfmetrics.registerFont(TTFont(_FONT_NAME, _path))
        break


# ─── Action: генерация PDF для выбранных заказов ───────────────────────────


@admin.action(description="📄 Выгрузить выбранные заказы в PDF")
def export_orders_pdf(modeladmin, request, queryset):
    """
    Генерирует PDF-документ со сводкой по выбранным заказам.
    PDF отображается на русском языке благодаря шрифту DejaVuSans.
    """
    buffer = io.BytesIO()
    page_w, page_h = A4
    p = canvas.Canvas(buffer, pagesize=A4)
    p.setFont(_FONT_NAME, 16)

    # ── Заголовок ──────────────────────────────────────────────────────────
    p.drawString(2 * cm, page_h - 2 * cm, "Список заказов")
    p.setFont(_FONT_NAME, 9)
    p.drawString(2 * cm, page_h - 2.7 * cm, f"Выгружено заказов: {queryset.count()}")

    # ── Линия-разделитель ──────────────────────────────────────────────────
    y = page_h - 3.3 * cm
    p.line(2 * cm, y, page_w - 2 * cm, y)

    # ── Шапка таблицы ─────────────────────────────────────────────────────
    y -= 0.7 * cm
    p.setFont(_FONT_NAME, 9)
    p.drawString(2.0 * cm, y, "№ заказа")
    p.drawString(5.5 * cm, y, "Покупатель")
    p.drawString(11.5 * cm, y, "Статус")
    p.drawString(15.0 * cm, y, "Сумма (руб.)")
    p.drawString(17.5 * cm, y, "Дата")

    p.line(2 * cm, y - 0.3 * cm, page_w - 2 * cm, y - 0.3 * cm)
    y -= 0.7 * cm

    STATUS_RU = {
        "new": "Новый",
        "processing": "В обработке",
        "shipped": "Отправлен",
        "delivered": "Доставлен",
        "canceled": "Отменён",
    }

    # ── Строки заказов ────────────────────────────────────────────────────
    for order in queryset.select_related("customer__user").prefetch_related(
        "items__product"
    ):
        if y < 3 * cm:  # новая страница, если места не хватает
            p.showPage()
            p.setFont(_FONT_NAME, 9)
            y = page_h - 2 * cm

        if order.customer:
            customer_name: str = (
                order.customer.user.get_full_name() or order.customer.user.username
            )
        else:
            customer_name = "—"
        status_label: str = STATUS_RU.get(order.status) or order.status
        date_str = order.created_at.strftime("%d.%m.%Y")

        p.drawString(2.0 * cm, y, f"№{order.id}")
        p.drawString(5.5 * cm, y, customer_name[:25])
        p.drawString(11.5 * cm, y, status_label)
        p.drawString(15.0 * cm, y, str(order.total_amount))
        p.drawString(17.5 * cm, y, date_str)
        y -= 0.6 * cm

        # Позиции заказа (мелким шрифтом)
        p.setFont(_FONT_NAME, 7)
        for item in order.items.all():
            if y < 3 * cm:
                p.showPage()
                p.setFont(_FONT_NAME, 7)
                y = page_h - 2 * cm
            product_name = item.product.name if item.product else "—"
            p.drawString(
                3.5 * cm,
                y,
                f"{product_name[:35]}  x{item.quantity}  —  {item.price} руб.",
            )
            y -= 0.5 * cm
        p.setFont(_FONT_NAME, 9)
        y -= 0.2 * cm  # отступ между заказами

    p.save()
    pdf_data = buffer.getvalue()
    buffer.close()

    response = HttpResponse(pdf_data, content_type="application/pdf")
    response["Content-Disposition"] = 'inline; filename="orders.pdf"'
    return response


# ─── Category ──────────────────────────────────────────────────────────────


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ("name", "slug", "product_count")
    search_fields = ("name",)
    prepopulated_fields = {"slug": ("name",)}
    list_display_links = ("name",)

    @admin.display(description="Количество товаров")
    def product_count(self, obj):
        return obj.products.count()


# ─── Brand ─────────────────────────────────────────────────────────────────


@admin.register(Brand)
class BrandAdmin(admin.ModelAdmin):
    list_display = ("name", "country", "product_count")
    search_fields = ("name", "country")

    @admin.display(description="Товаров")
    def product_count(self, obj):
        return obj.products.count()


# ─── Tag ───────────────────────────────────────────────────────────────────


@admin.register(Tag)
class TagAdmin(admin.ModelAdmin):
    list_display = ("name",)
    search_fields = ("name",)


# ─── ProductTag (through model) ────────────────────────────────────────────


class ProductTagInline(admin.TabularInline):
    model = ProductTag
    extra = 8
    fields = ("tag", "added_at")
    readonly_fields = ("added_at",)


@admin.register(ProductTag)
class ProductTagAdmin(admin.ModelAdmin):
    list_display = ("product", "tag", "added_at")
    list_filter = ("tag",)
    search_fields = ("product__name", "tag__name")
    readonly_fields = ("added_at",)


# ─── Product ───────────────────────────────────────────────────────────────


class ProductImageInline(admin.TabularInline):
    model = ProductImage
    extra = 1
    fields = ("image", "alt")


class SpecificationInline(admin.TabularInline):
    model = Specification
    extra = 1
    fields = ("name", "value")


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = (
        "name",
        "brand",
        "category",
        "price",
        "stock",
        "in_stock_status",
        "created_at",
        "updated_at",
    )
    list_filter = ("category", "brand", "available", "tags")
    search_fields = ("name", "description", "brand__name")
    # filter_horizontal убран — теги теперь через ProductTagInline (through-модель)
    date_hierarchy = "created_at"
    list_display_links = ("name",)
    raw_id_fields = ("category", "brand")
    readonly_fields = ("created_at", "updated_at")
    inlines = [ProductTagInline, ProductImageInline, SpecificationInline]

    @admin.display(description="Наличие", boolean=True)
    def in_stock_status(self, obj):
        return obj.stock > 0


# ─── ProductImage ──────────────────────────────────────────────────────────


@admin.register(ProductImage)
class ProductImageAdmin(admin.ModelAdmin):
    list_display = ("product", "image", "alt")
    search_fields = ("product__name",)


# ─── Specification ─────────────────────────────────────────────────────────


@admin.register(Specification)
class SpecificationAdmin(admin.ModelAdmin):
    list_display = ("product", "name", "value")
    list_filter = ("product",)
    search_fields = ("product__name", "name", "value")


# ─── Review ────────────────────────────────────────────────────────────────


@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    list_display = ("product", "customer", "rating", "created_at")
    list_filter = ("rating", "product")
    search_fields = ("comment", "customer__user__username", "product__name")
    date_hierarchy = "created_at"
    readonly_fields = ("created_at",)


# ─── Customer ──────────────────────────────────────────────────────────────


@admin.register(Customer)
class CustomerAdmin(admin.ModelAdmin):
    list_display = ("user", "phone", "address")
    search_fields = ("user__username", "phone", "address")
    raw_id_fields = ("user",)


# ─── Order ─────────────────────────────────────────────────────────────────


class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 0
    raw_id_fields = ("product",)


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "customer",
        "created_at",
        "status",
        "total_amount",
        "payment_status",
    )
    list_filter = ("status", "created_at")
    search_fields = ("customer__user__username", "id")
    date_hierarchy = "created_at"
    list_display_links = ("id",)
    readonly_fields = ("created_at", "total_amount")
    inlines = [OrderItemInline]
    actions = [export_orders_pdf]

    @admin.display(description="Оплачен")
    def payment_status(self, obj):
        return hasattr(obj, "payment")


# ─── OrderItem ─────────────────────────────────────────────────────────────


@admin.register(OrderItem)
class OrderItemAdmin(admin.ModelAdmin):
    list_display = ("order", "product", "quantity", "price")
    list_filter = ("order__status",)
    search_fields = ("product__name", "order__id")
    raw_id_fields = ("order", "product")


# ─── Payment ───────────────────────────────────────────────────────────────


@admin.register(Payment)
class PaymentAdmin(admin.ModelAdmin):
    list_display = ("order", "amount", "method", "paid_at")
    list_filter = ("method",)
    search_fields = ("order__id",)
    date_hierarchy = "paid_at"
    readonly_fields = ("paid_at",)


# ─── Supplier ──────────────────────────────────────────────────────────────


@admin.register(Supplier)
class SupplierAdmin(admin.ModelAdmin):
    list_display = ("name", "contact_email", "phone", "website", "document")
    search_fields = ("name", "contact_email", "website")

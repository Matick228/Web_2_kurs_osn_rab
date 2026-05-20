from django.contrib import admin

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
    """
    Inline для явной M2M-через-through-модели ProductTag.
    Показывает тег и дату добавления прямо в форме товара.
    """

    model = ProductTag
    extra = 1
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
    list_display = ("name", "contact_email", "phone")
    search_fields = ("name", "contact_email")

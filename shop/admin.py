from django.contrib import admin
from django.utils.html import format_html
from .models import (
    Category, Brand, Tag, Product, ProductImage,
    Specification, Customer, Order, OrderItem,
    Payment, Review, Supplier
)



class CategoryAdmin(admin.ModelAdmin):
    list_display = ('name', 'slug', 'product_count')
    search_fields = ('name',)
    prepopulated_fields = {'slug': ('name',)}
    list_display_links = ('name',)

    @admin.display(description='Количество товаров')
    def product_count(self, obj):
        return obj.products.count()


class BrandAdmin(admin.ModelAdmin):
    list_display = ('name', 'country', 'product_count')
    search_fields = ('name', 'country')

    @admin.display(description='Товаров')
    def product_count(self, obj):
        return obj.products.count()



class TagAdmin(admin.ModelAdmin):
    list_display = ('name',)
    search_fields = ('name',)



class ProductImageInline(admin.TabularInline):
    model = ProductImage
    extra = 1
    fields = ('image', 'alt')


class SpecificationInline(admin.TabularInline):
    model = Specification
    extra = 1
    fields = ('name', 'value')


class ProductAdmin(admin.ModelAdmin):
    # list_display + собственный метод с @admin.display
    list_display = (
        'name', 'brand', 'category', 'price', 'stock',
        'in_stock_status', 'created_at', 'updated_at'
    )
    list_filter = ('category', 'brand', 'available', 'tags')
    search_fields = ('name', 'description', 'brand__name')
    filter_horizontal = ('tags',)  # для ManyToMany
    date_hierarchy = 'created_at'
    list_display_links = ('name',)
    raw_id_fields = ('category', 'brand')  # удобный поиск во всплывающем окне
    readonly_fields = ('created_at', 'updated_at')
    inlines = [ProductImageInline, SpecificationInline]

    @admin.display(description='Наличие', boolean=True)
    def in_stock_status(self, obj):
        return obj.stock > 0


class ProductImageAdmin(admin.ModelAdmin):
    list_display = ('product', 'image', 'alt')
    search_fields = ('product__name',)



class SpecificationAdmin(admin.ModelAdmin):
    list_display = ('product', 'name', 'value')
    list_filter = ('product',)
    search_fields = ('product__name', 'name', 'value')



class ReviewAdmin(admin.ModelAdmin):
    list_display = ('product', 'customer', 'rating', 'created_at')
    list_filter = ('rating', 'product')
    search_fields = ('comment', 'customer__user__username', 'product__name')
    date_hierarchy = 'created_at'
    readonly_fields = ('created_at',)



class CustomerAdmin(admin.ModelAdmin):
    list_display = ('user', 'phone', 'address')
    search_fields = ('user__username', 'phone', 'address')
    raw_id_fields = ('user',)


class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 0
    raw_id_fields = ('product',)


class OrderAdmin(admin.ModelAdmin):
    list_display = ('id', 'customer', 'created_at', 'status', 'total_amount', 'payment_status')
    list_filter = ('status', 'created_at')
    search_fields = ('customer__user__username', 'id')
    date_hierarchy = 'created_at'
    list_display_links = ('id',)
    readonly_fields = ('created_at', 'total_amount')
    inlines = [OrderItemInline]

    @admin.display(description='Оплачен')
    def payment_status(self, obj):
        return hasattr(obj, 'payment')



class OrderItemAdmin(admin.ModelAdmin):
    list_display = ('order', 'product', 'quantity', 'price')
    list_filter = ('order__status',)
    search_fields = ('product__name', 'order__id')
    raw_id_fields = ('order', 'product')



class PaymentAdmin(admin.ModelAdmin):
    list_display = ('order', 'amount', 'method', 'paid_at')
    list_filter = ('method',)
    search_fields = ('order__id',)
    date_hierarchy = 'paid_at'
    readonly_fields = ('paid_at',)



class SupplierAdmin(admin.ModelAdmin):
    list_display = ('name', 'contact_email', 'phone')
    search_fields = ('name', 'contact_email')



admin.site.register(Category, CategoryAdmin)
admin.site.register(Brand, BrandAdmin)
admin.site.register(Tag, TagAdmin)
admin.site.register(Product, ProductAdmin)
admin.site.register(ProductImage, ProductImageAdmin)
admin.site.register(Specification, SpecificationAdmin)
admin.site.register(Review, ReviewAdmin)
admin.site.register(Customer, CustomerAdmin)
admin.site.register(Order, OrderAdmin)
admin.site.register(OrderItem, OrderItemAdmin)
admin.site.register(Payment, PaymentAdmin)
admin.site.register(Supplier, SupplierAdmin)
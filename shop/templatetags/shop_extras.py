from django import template

from ..models import Product

register = template.Library()


@register.simple_tag
def shop_name():
    return "ГарнитураМаркет"


@register.simple_tag(takes_context=True)
def products_count(context):
    products = context.get("products")
    if products:
        # products — это объект Page (пагинатор), count берём через paginator
        total = products.paginator.count
        return f"Показано {total} товаров"
    return "Нет товаров"


@register.inclusion_tag("shop/latest_products.html")
def show_latest_products(count=5):
    latest_products = Product.objects.available()[:count]
    return {"latest_products": latest_products}

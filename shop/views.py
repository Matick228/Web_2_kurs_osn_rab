from django.contrib.auth import login
from django.contrib.auth.forms import UserCreationForm
from django.core.paginator import EmptyPage, PageNotAnInteger, Paginator
from django.db.models import Avg, Max
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone

from .models import Product


def product_list(request):
    products = (
        Product.objects.available()
        .filter(price__lte=20000)
        .exclude(stock=0)
        .order_by("-created_at")
    )

    avg_price = products.aggregate(Avg("price"))
    max_price = products.aggregate(Max("price"))

    paginator = Paginator(products, 6)
    page = request.GET.get("page")
    try:
        products_page = paginator.page(page)
    except PageNotAnInteger:
        products_page = paginator.page(1)
    except EmptyPage:
        products_page = paginator.page(paginator.num_pages)

    context = {
        "products": products_page,
        "avg_price": avg_price["price__avg"],
        "max_price": max_price["price__max"],
        "now": timezone.now(),
    }
    return render(request, "shop/product_list.html", context)


def product_detail(request, slug):
    product = get_object_or_404(Product, slug=slug)
    return render(request, "shop/product_detail.html", {"product": product})


def register(request):
    if request.method == "POST":
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect("product_list")
    else:
        form = UserCreationForm()
    return render(request, "registration/register.html", {"form": form})

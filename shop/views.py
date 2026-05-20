from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.forms import UserCreationForm
from django.core.paginator import EmptyPage, PageNotAnInteger, Paginator
from django.db.models import Avg, Max
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone

from .forms import CategoryForm, ProductForm, ReviewForm
from .models import Category, Customer, Product

# ─── Каталог ───────────────────────────────────────────────────────────────


def product_list(request):
    """
    Список доступных товаров с пагинацией.
    Демонстрирует select_related() и prefetch_related().
    """
    products = (
        Product.objects.available()
        .filter(price__lte=20000)
        .exclude(stock=0)
        # select_related() — JOIN для ForeignKey полей (1 запрос вместо N)
        .select_related("category", "brand")
        # prefetch_related() — отдельный запрос для M2M и обратных FK
        .prefetch_related("tags", "images")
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

    return render(
        request,
        "shop/product_list.html",
        {
            "products": products_page,
            "avg_price": avg_price["price__avg"],
            "max_price": max_price["price__max"],
            "now": timezone.now(),
        },
    )


# ─── Детальная страница товара ─────────────────────────────────────────────


def product_detail(request, slug):
    """
    Страница товара с формой отзыва.
    Демонстрирует select_related(), prefetch_related() и сеансы Django.
    """
    product = get_object_or_404(
        Product.objects.select_related("category", "brand").prefetch_related(
            "tags",
            "images",
            "specifications",
            "reviews__customer__user",
        ),
        slug=slug,
    )

    # ── Сеанс: история просмотренных товаров ──────────────────────────────
    history = request.session.get("recently_viewed", [])
    if slug in history:
        history.remove(slug)
    history.insert(0, slug)  # текущий товар — первым
    request.session["recently_viewed"] = history[:6]  # храним последние 6

    # Загружаем объекты для показа (без текущего товара)
    other_slugs = [s for s in history if s != slug]
    recently_viewed = Product.objects.filter(slug__in=other_slugs).select_related(
        "category"
    )

    review_form = ReviewForm()
    return render(
        request,
        "shop/product_detail.html",
        {
            "product": product,
            "recently_viewed": recently_viewed,
            "review_form": review_form,
        },
    )


# ─── CRUD: Товар ───────────────────────────────────────────────────────────


def product_create(request):
    """
    Создание нового товара через ModelForm.
    Демонстрирует save(commit=False) перед сохранением.
    """
    if request.method == "POST":
        form = ProductForm(request.POST)
        if form.is_valid():
            # commit=False — получаем объект без записи в БД
            product = form.save(commit=False)
            # Здесь можно модифицировать product до сохранения
            product.save()
            form.save_m2m()  # сохраняем M2M-связи
            messages.success(request, f"Товар «{product.name}» успешно создан!")
            return redirect("product_detail", slug=product.slug)
    else:
        form = ProductForm()

    return render(
        request,
        "shop/product_form.html",
        {
            "form": form,
            "title": "Создать товар",
            "btn_label": "Создать",
        },
    )


def product_edit(request, slug):
    """Редактирование существующего товара."""
    product = get_object_or_404(Product, slug=slug)

    if request.method == "POST":
        form = ProductForm(request.POST, instance=product)
        if form.is_valid():
            updated = (
                form.save()
            )  # commit=True по умолчанию — внутри ProductForm.save()
            messages.success(request, f"Товар «{updated.name}» обновлён!")
            return redirect("product_detail", slug=updated.slug)
    else:
        form = ProductForm(instance=product)

    return render(
        request,
        "shop/product_form.html",
        {
            "form": form,
            "title": f"Редактировать: {product.name}",
            "btn_label": "Сохранить изменения",
            "product": product,
        },
    )


def product_delete(request, slug):
    """Подтверждение и удаление товара."""
    product = get_object_or_404(Product, slug=slug)

    if request.method == "POST":
        name = product.name
        product.delete()
        messages.success(request, f"Товар «{name}» удалён.")
        return redirect("product_list")

    return render(
        request,
        "shop/product_confirm_delete.html",
        {
            "product": product,
        },
    )


# ─── CRUD: Категория ───────────────────────────────────────────────────────


def category_list(request):
    """
    Список категорий.
    Демонстрирует prefetch_related() для обратного FK (products).
    """
    categories = Category.objects.prefetch_related("products").order_by(
        "name"
    )  # prefetch обратного FK
    return render(
        request,
        "shop/category_list.html",
        {
            "categories": categories,
        },
    )


def category_create(request):
    """Создание новой категории."""
    if request.method == "POST":
        form = CategoryForm(request.POST)
        if form.is_valid():
            category = form.save()
            messages.success(request, f"Категория «{category.name}» создана!")
            return redirect("category_list")
    else:
        form = CategoryForm()

    return render(
        request,
        "shop/category_form.html",
        {
            "form": form,
            "title": "Создать категорию",
            "btn_label": "Создать",
        },
    )


def category_edit(request, pk):
    """Редактирование категории."""
    category = get_object_or_404(Category, pk=pk)

    if request.method == "POST":
        form = CategoryForm(request.POST, instance=category)
        if form.is_valid():
            updated = form.save()
            messages.success(request, f"Категория «{updated.name}» обновлена!")
            return redirect("category_list")
    else:
        form = CategoryForm(instance=category)

    return render(
        request,
        "shop/category_form.html",
        {
            "form": form,
            "title": f"Редактировать: {category.name}",
            "btn_label": "Сохранить",
            "category": category,
        },
    )


def category_delete(request, pk):
    """Подтверждение и удаление категории."""
    category = get_object_or_404(Category, pk=pk)

    if request.method == "POST":
        name = category.name
        category.delete()
        messages.success(request, f"Категория «{name}» удалена.")
        return redirect("category_list")

    return render(
        request,
        "shop/category_confirm_delete.html",
        {
            "category": category,
        },
    )


# ─── Отзыв ─────────────────────────────────────────────────────────────────


def review_add(request, slug):
    """
    Добавление отзыва к товару.
    Демонстрирует save(commit=False) для установки product и customer
    перед записью в БД.
    """
    product = get_object_or_404(
        Product.objects.select_related("category", "brand").prefetch_related(
            "tags", "images", "specifications", "reviews__customer__user"
        ),
        slug=slug,
    )

    if request.method == "POST":
        form = ReviewForm(request.POST)
        if form.is_valid():
            # commit=False — не сохраняем сразу, нужно добавить product
            review = form.save(commit=False)
            review.product = product
            if request.user.is_authenticated:
                customer, _ = Customer.objects.get_or_create(user=request.user)
                review.customer = customer
            review.save()  # теперь сохраняем с заполненными полями
            messages.success(request, "Ваш отзыв добавлен. Спасибо!")
            return redirect("product_detail", slug=slug)
        else:
            # При ошибках — возвращаем страницу товара с формой
            messages.error(request, "Пожалуйста, исправьте ошибки в форме отзыва.")
            return render(
                request,
                "shop/product_detail.html",
                {
                    "product": product,
                    "review_form": form,
                },
            )

    return redirect("product_detail", slug=slug)


# ─── Регистрация ───────────────────────────────────────────────────────────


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

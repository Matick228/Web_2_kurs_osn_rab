from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.forms import UserCreationForm
from django.core.paginator import EmptyPage, PageNotAnInteger, Paginator
from django.db.models import Avg, Count, Max, Min, Q, Sum
from django.http import HttpResponseRedirect
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.utils import timezone

from .forms import (
    CategoryForm,
    ProductForm,
    ProductSearchForm,
    ReviewForm,
    SupplierForm,
)
from .models import Brand, Category, Customer, Product, Review, Supplier

# ─── Главная страница ──────────────────────────────────────────────────────

# ─── Каталог ───────────────────────────────────────────────────────────────


def product_list(request):

    products = (
        Product.objects.available()
        .filter(price__lte=20000)
        .exclude(stock=0)
        # select_related()
        .select_related("category", "brand")
        # prefetch_related()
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

    #  история просмотра товаров
    history = request.session.get("recently_viewed", [])
    if slug in history:
        history.remove(slug)
    history.insert(0, slug)  # текущий товар — первым
    request.session["recently_viewed"] = history[:6]  # храним последние 6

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


# ─── Поиск товаров ─────────────────────────────────────────────────────────


def product_search(request):
    """
    Демонстрирует:
      - Chaining filters (цепочка .filter().filter())
      - __icontains — поиск без учёта регистра
      - __contains  — поиск с учётом регистра
      - Limiting QuerySets [:10]
      - values(), values_list(), values_list(flat=True)
      - count(), exists()
      - update(), delete() — через POST-действие «Демо QuerySet»
      - HttpResponseRedirect — редирект при пустом запросе и после POST
      - form.is_valid() и form.cleaned_data
    """
    form = ProductSearchForm(request.GET or None)
    results = []
    qs_info = {}

    # ── POST: демонстрация update() и delete() ────────────────────────────
    if request.method == "POST":
        action = request.POST.get("action", "")
        search_query = request.POST.get("query", "").strip()

        if action == "qs_demo":
            # Безопасная демонстрация: создаём временный объект → update() → delete()
            tmp = Product(
                name=f"[DEMO-{int(timezone.now().timestamp())}]",
                price=1,
                stock=0,
                available=False,
            )
            tmp.save()
            saved_pk = tmp.pk

            # update() — массовое обновление по фильтру
            updated_n = Product.objects.filter(pk=saved_pk).update(
                available=True, stock=5
            )

            # delete() — удаление по фильтру
            deleted_n, _ = Product.objects.filter(pk=saved_pk).delete()

            messages.info(
                request,
                f"Демо QuerySet: "
                f"create() → pk={saved_pk} | "
                f"update() изменил {updated_n} запись | "
                f"delete() удалил {deleted_n} запись.",
            )

        # HttpResponseRedirect — перенаправление после POST (PRG-паттерн)
        redirect_url = reverse("product_search")
        if search_query:
            redirect_url += f"?query={search_query}"
        return HttpResponseRedirect(redirect_url)

    # ── GET: поиск ────────────────────────────────────────────────────────
    if form.is_valid():
        query = form.cleaned_data.get("query", "").strip()
        max_price = form.cleaned_data.get("max_price")

        if not query:
            # HttpResponseRedirect при пустом запросе — на главную
            return HttpResponseRedirect(reverse("product_list"))

        # __icontains — поиск без учёта регистра
        qs = Product.objects.filter(name__icontains=query)

        # Chaining filters — цепочка .filter().filter()
        qs = qs.filter(available=True)
        if max_price:
            qs = qs.filter(price__lte=max_price)

        # __contains — поиск с учётом регистра (в описании)
        qs_contains = Product.objects.filter(description__contains=query)

        # count() — количество найденных записей
        qs_info["count"] = qs.count()
        # exists() — есть ли хоть одна запись
        qs_info["exists"] = qs.exists()
        # values() — QuerySet словарей
        qs_info["values"] = list(qs.values("name", "price")[:3])
        # values_list() — QuerySet кортежей
        qs_info["values_list"] = list(qs.values_list("name", "price")[:5])
        # values_list(flat=True) — плоский список значений
        qs_info["values_flat"] = list(qs.values_list("name", flat=True)[:5])
        # __contains — результат
        qs_info["contains_count"] = qs_contains.count()
        # сохраняем запрос для POST-формы
        qs_info["query"] = query

        # Limiting QuerySets [:10]
        results = list(qs.select_related("category", "brand")[:10])

    return render(
        request,
        "shop/product_search.html",
        {
            "form": form,
            "results": results,
            "qs_info": qs_info,
        },
    )


# ─── Список поставщиков ────────────────────────────────────────────────────


def supplier_list(request):
    """
    Демонстрирует QuerySet-методы:
      - count(), exists()
      - values(), values_list(flat=True)
      - Limiting QuerySets [:5]
    """
    all_suppliers = Supplier.objects.all()

    # count() — общее количество записей
    total = all_suppliers.count()

    # exists() — есть ли хоть один поставщик
    has_suppliers = all_suppliers.exists()

    # values() — список словарей с выбранными полями
    supplier_dicts = list(all_suppliers.values("name", "contact_email", "website")[:5])

    # values_list(flat=True) — плоский список имён
    supplier_names = list(all_suppliers.values_list("name", flat=True))

    # Limiting QuerySets [:5] — последние 5 поставщиков
    recent = all_suppliers.order_by("-id")[:5]

    return render(
        request,
        "shop/supplier_list.html",
        {
            "suppliers": recent,
            "total": total,
            "has_suppliers": has_suppliers,
            "supplier_dicts": supplier_dicts,
            "supplier_names": supplier_names,
        },
    )


# ─── Добавить поставщика ───────────────────────────────────────────────────


def supplier_create(request):
    """
    Демонстрирует:
      - SupplierForm с fields, exclude, widgets, labels, help_texts, error_messages
      - forms.CharField(widget=forms.Textarea) — поле notes
      - class Media — {{ form.media }} в шаблоне
      - request.FILES — обязателен при наличии FileField
      - form.is_valid() и form.cleaned_data
      - HttpResponseRedirect после успешного сохранения
    """
    if request.method == "POST":
        # request.FILES — передаём загружаемые файлы в форму
        form = SupplierForm(request.POST, request.FILES)
        if form.is_valid():
            # form.cleaned_data — словарь с проверенными данными
            notes = form.cleaned_data.get("notes", "")
            supplier = form.save()
            info = f"Поставщик «{supplier.name}» добавлен."
            if notes:
                info += f" Примечания: {notes[:60]}"
            messages.success(request, info)
            # HttpResponseRedirect — явный редирект на список
            return HttpResponseRedirect(reverse("supplier_list"))
    else:
        form = SupplierForm()

    return render(
        request,
        "shop/supplier_form.html",
        {
            "form": form,
            "title": "Добавить поставщика",
        },
    )


# ─── Главная страница ──────────────────────────────────────────────────────


def home(request):
    """
    Главная страница ГарнитураМаркет.

    Цели страницы:
      1. Найти нужный товар — поиск + каталог по категориям
      2. Оценить лучшие товары — топ по рейтингам покупателей
      3. Узнать о новинках — последние поступления в каталог

    QuerySet-демонстрация:
      filter()   → new_arrivals: filter(available=True)
      exclude()  → new_arrivals: exclude(stock=0)
      order_by() → new_arrivals: order_by('-created_at')
      all()      → categories: Category.objects.all()
      distinct() → popular_brands: .distinct()
      Aggregate  → stats: Count, Avg, Max, Min, Sum

    Бизнес-логика:
      1. «Товар дня» — лучший рейтинг при минимальной цене в своём сегменте
      2. «Вам может понравиться» — рекомендации по истории просмотров из сессии
    """

    # ── 1. Статистика магазина — агрегатные функции COUNT / AVG / MAX / MIN / SUM
    stats = Product.objects.aggregate(
        total=Count("id"),
        avg_price=Avg("price"),
        max_price=Max("price"),
        min_price=Min("price"),
        total_stock=Sum("stock"),
    )
    stats["categories_count"] = Category.objects.count()
    stats["reviews_count"] = Review.objects.count()
    stats["brands_count"] = (
        Brand.objects.filter(products__available=True).distinct().count()
    )

    # ── 2. Новинки — filter() + exclude() + order_by() + Limiting [:6]
    new_arrivals = (
        Product.objects.filter(available=True)  # filter()
        .exclude(stock=0)  # exclude()
        .select_related("category", "brand")
        .prefetch_related("images", "tags")
        .order_by("-created_at")[
              # order_by()
            :6
        ]  # Limiting QuerySet
    )

    # ── 3. Топ по рейтингу — annotate(Avg) + order_by
    top_rated = (
        Product.objects.filter(available=True)
        .annotate(
            avg_rating=Avg("reviews__rating"),
            review_count=Count("reviews"),
        )
        .filter(review_count__gt=0)
        .select_related("category", "brand")
        .prefetch_related("images")
        .order_by("-avg_rating", "-review_count")[:5]
    )

    # ── 4. Категории — all() + annotate(Count)
    categories = (
        Category.objects.all()
        .annotate(  # all()
            product_count=Count("products", filter=Q(products__available=True))
        )
        .order_by("-product_count")
    )

    # ── 5. Популярные бренды — filter() + distinct()
    popular_brands = (
        Brand.objects.filter(products__available=True)  # filter()
        .annotate(product_count=Count("products", distinct=True))
        .distinct()  # distinct()
        .order_by("-product_count")[:6]
    )

    # ── Бизнес-логика 1: Товар дня ─────────────────────────────────────────
    # Лучший рейтинг + при этом минимальная цена (лучшее соотношение цена/качество)
    deal_of_day = (
        Product.objects.filter(available=True)
        .annotate(avg_rating=Avg("reviews__rating"))
        .filter(avg_rating__isnull=False)
        .select_related("category", "brand")
        .prefetch_related("images")
        .order_by("-avg_rating", "price")
        .first()
    )

    # ── Бизнес-логика 2: Рекомендации по истории просмотров (сессия) ───────
    recently_viewed_slugs = request.session.get("recently_viewed", [])
    recently_viewed = []
    if recently_viewed_slugs:
        # Показываем товары из той же категории, что последний просмотренный,
        # исключая уже просмотренные
        last_slug = recently_viewed_slugs[0]
        last_product = Product.objects.filter(slug=last_slug).first()
        if last_product and last_product.category:
            recently_viewed = list(
                Product.objects.filter(
                    available=True,
                    category=last_product.category,
                )
                .exclude(slug__in=recently_viewed_slugs)
                .select_related("category", "brand")
                .prefetch_related("images")[:4]
            )

    # ── Поиск на главной (GET ?q=) ──────────────────────────────────────────
    search_query = request.GET.get("q", "").strip()
    search_results = []
    if search_query:
        search_results = list(
            Product.objects.filter(available=True)
            .filter(
                Q(name__icontains=search_query)
                | Q(description__icontains=search_query)
                | Q(brand__name__icontains=search_query)
                | Q(category__name__icontains=search_query)
            )
            .select_related("category", "brand")
            .prefetch_related("images")[:8]
        )

    return render(
        request,
        "shop/home.html",
        {
            "stats": stats,
            "new_arrivals": new_arrivals,
            "top_rated": top_rated,
            "categories": categories,
            "popular_brands": popular_brands,
            "deal_of_day": deal_of_day,
            "recently_viewed": recently_viewed,
            "search_query": search_query,
            "search_results": search_results,
        },
    )

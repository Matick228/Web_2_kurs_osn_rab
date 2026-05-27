from django.contrib.auth import views as auth_views
from django.urls import path

from . import views

urlpatterns = [
    # ── Каталог ────────────────────────────────────────────────────────────
    path("", views.home, name="home"),
    path("catalog/", views.product_list, name="product_list"),
    path("product/<slug:slug>/", views.product_detail, name="product_detail"),
    # ── CRUD: Товар ────────────────────────────────────────────────────────
    path("products/create/", views.product_create, name="product_create"),
    path("products/<slug:slug>/edit/", views.product_edit, name="product_edit"),
    path("products/<slug:slug>/delete/", views.product_delete, name="product_delete"),
    # ── CRUD: Категории ────────────────────────────────────────────────────
    path("categories/", views.category_list, name="category_list"),
    path("categories/create/", views.category_create, name="category_create"),
    path("categories/<int:pk>/edit/", views.category_edit, name="category_edit"),
    path("categories/<int:pk>/delete/", views.category_delete, name="category_delete"),
    # ── Отзывы ─────────────────────────────────────────────────────────────
    path("products/<slug:slug>/review/", views.review_add, name="review_add"),
    # ── Поиск и поставщики ────────────────────────────────────────────────
    path("search/", views.product_search, name="product_search"),
    path("suppliers/", views.supplier_list, name="supplier_list"),
    path("suppliers/add/", views.supplier_create, name="supplier_create"),
    # ── Аутентификация ─────────────────────────────────────────────────────
    path("register/", views.register, name="register"),
    path(
        "login/",
        auth_views.LoginView.as_view(template_name="registration/login.html"),
        name="login",
    ),
    path(
        "logout/",
        auth_views.LogoutView.as_view(next_page="home"),
        name="logout",
    ),
]

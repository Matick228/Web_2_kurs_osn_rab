import re

from django import forms

from .models import Category, Product, Review

# ─── Форма категории ───────────────────────────────────────────────────────


class CategoryForm(forms.ModelForm):
    """
    ModelForm для модели Category.
    Демонстрирует:
      - Meta widgets (кастомные виджеты в классе Meta)
      - clean_<fieldname>() для валидации slug
    """

    class Meta:
        model = Category
        fields = ["name", "slug"]
        # ── Meta widgets ──────────────────────────────────────────────────
        widgets = {
            "name": forms.TextInput(
                attrs={
                    "class": "form-input",
                    "placeholder": "Например: Наушники",
                    "autofocus": True,
                }
            ),
            "slug": forms.TextInput(
                attrs={
                    "class": "form-input",
                    "placeholder": "Оставьте пустым для автозаполнения",
                }
            ),
        }
        labels = {
            "name": "Название категории",
            "slug": "URL-идентификатор (slug)",
        }
        help_texts = {
            "slug": (
                "Только строчные латинские буквы, цифры и дефисы. "
                "Оставьте пустым — slug сформируется автоматически из названия."
            ),
        }

    # ── clean_<fieldname>() ───────────────────────────────────────────────
    def clean_slug(self):
        """
        Валидация поля slug: допускаются только строчные буквы,
        цифры и дефисы. Пустое значение допустимо — slug
        будет сгенерирован методом save() модели.
        """
        slug = self.cleaned_data.get("slug", "").strip()
        if slug and not re.match(r"^[a-z0-9]+(?:-[a-z0-9]+)*$", slug):
            raise forms.ValidationError(
                "Slug может содержать только строчные латинские буквы, "
                "цифры и дефисы. Начинаться и заканчиваться дефисом нельзя."
            )
        return slug

    def clean_name(self):
        name = self.cleaned_data.get("name", "").strip()
        if len(name) < 2:
            raise forms.ValidationError(
                "Название категории должно содержать не менее 2 символов."
            )
        return name


# ─── Форма товара ──────────────────────────────────────────────────────────


class ProductForm(forms.ModelForm):
    """
    ModelForm для модели Product.
    Демонстрирует:
      - Meta widgets
      - clean_name() — валидация названия
      - clean_price() — валидация цены
      - save(commit=True/False) — переопределённый save согласно учебнику стр. 288
    """

    class Meta:
        model = Product
        fields = [
            "name",
            "slug",
            "description",
            "price",
            "stock",
            "available",
            "category",
            "brand",
        ]
        # ── Meta widgets ──────────────────────────────────────────────────
        widgets = {
            "name": forms.TextInput(
                attrs={
                    "class": "form-input",
                    "placeholder": "Название товара",
                    "autofocus": True,
                }
            ),
            "slug": forms.TextInput(
                attrs={
                    "class": "form-input",
                    "placeholder": "Оставьте пустым для автозаполнения",
                }
            ),
            "description": forms.Textarea(
                attrs={
                    "class": "form-textarea",
                    "rows": 5,
                    "placeholder": "Подробное описание товара...",
                }
            ),
            "price": forms.NumberInput(
                attrs={
                    "class": "form-input",
                    "step": "0.01",
                    "min": "0.01",
                }
            ),
            "stock": forms.NumberInput(
                attrs={
                    "class": "form-input",
                    "min": "0",
                }
            ),
            "available": forms.CheckboxInput(
                attrs={
                    "class": "form-checkbox",
                }
            ),
            "category": forms.Select(
                attrs={
                    "class": "form-select",
                }
            ),
            "brand": forms.Select(
                attrs={
                    "class": "form-select",
                }
            ),
        }
        help_texts = {
            "slug": "Оставьте пустым — заполнится автоматически из названия.",
            "available": "Снимите галочку, чтобы скрыть товар из каталога.",
        }

    # ── clean_<fieldname>() ───────────────────────────────────────────────
    def clean_name(self):
        """Название товара должно содержать не менее 3 символов."""
        name = self.cleaned_data.get("name", "").strip()
        if len(name) < 3:
            raise forms.ValidationError(
                "Название товара должно содержать не менее 3 символов."
            )
        return name

    def clean_price(self):
        """Цена должна быть положительной и не превышать разумный максимум."""
        price = self.cleaned_data.get("price")
        if price is not None:
            if price <= 0:
                raise forms.ValidationError("Цена должна быть больше нуля.")
            if price > 10_000_000:
                raise forms.ValidationError("Цена не может превышать 10 000 000 ₽.")
        return price

    # ── save(commit=True) — учебник стр. 288 ─────────────────────────────
    def save(self, commit=True):
        """
        Переопределённый save():
          - commit=False  → создаём объект модели без записи в БД,
                            что позволяет изменить поля перед сохранением.
          - commit=True   → сохраняем объект, затем вызываем save_m2m()
                            для записи ManyToMany-связей.
        Это стандартный паттерн из учебника (стр. 288).
        """
        # Получаем экземпляр модели без записи в БД
        instance = super().save(commit=False)

        # Здесь можно изменить поля instance до записи в БД.
        # slug сгенерируется автоматически в методе save() модели.

        if commit:
            instance.save()
            # ВАЖНО: save_m2m() нужно вызвать явно после instance.save(),
            # потому что мы использовали commit=False в super().save()
            self.save_m2m()

        return instance


# ─── Форма отзыва ──────────────────────────────────────────────────────────


class ReviewForm(forms.ModelForm):
    """
    ModelForm для модели Review.
    Демонстрирует:
      - Meta widgets с кастомными choices для рейтинга
      - clean_comment() — валидация минимальной длины
    """

    class Meta:
        model = Review
        fields = ["rating", "comment"]
        # ── Meta widgets ──────────────────────────────────────────────────
        widgets = {
            "rating": forms.Select(
                attrs={"class": "form-select"},
                choices=[
                    (1, "★☆☆☆☆  — Ужасно (1/5)"),
                    (2, "★★☆☆☆  — Плохо (2/5)"),
                    (3, "★★★☆☆  — Нормально (3/5)"),
                    (4, "★★★★☆  — Хорошо (4/5)"),
                    (5, "★★★★★  — Отлично (5/5)"),
                ],
            ),
            "comment": forms.Textarea(
                attrs={
                    "class": "form-textarea",
                    "rows": 4,
                    "placeholder": "Поделитесь впечатлением о товаре...",
                }
            ),
        }
        labels = {
            "rating": "Оценка",
            "comment": "Комментарий",
        }
        help_texts = {
            "comment": "Не обязательно, но минимум 10 символов если заполняете.",
        }

    # ── clean_<fieldname>() ───────────────────────────────────────────────
    def clean_comment(self):
        """Если комментарий заполнен — он должен быть осмысленным (≥ 10 символов)."""
        comment = self.cleaned_data.get("comment", "").strip()
        if comment and len(comment) < 10:
            raise forms.ValidationError(
                "Комментарий слишком короткий. Напишите хотя бы 10 символов."
            )
        return comment

"""
Миграция 0003: добавление явной промежуточной модели ProductTag (through=)
и изменение product.tags на её использование.

Используется SeparateDatabaseAndState, потому что Django не позволяет
напрямую добавлять through= к уже существующему ManyToManyField через
обычный AlterField. Вместо этого:
  - database_operations: переименовываем старую таблицу, создаём новую с нужной структурой
  - state_operations: обновляем состояние миграций (что Django «думает» о поле)
"""

import datetime

import django.db.models.deletion
from django.db import migrations, models


def copy_tags_to_through_table(apps, schema_editor):
    """
    Копирует записи из старой неявной M2M-таблицы (shop_product_tags)
    в новую явную через-модель (shop_producttag).
    Использует raw SQL, т.к. старая таблица не имеет модели в Django.
    """
    db = schema_editor.connection
    now = datetime.datetime.now().isoformat()

    with db.cursor() as cursor:
        # Проверяем существование старой таблицы
        cursor.execute(
            "SELECT name FROM sqlite_master WHERE type='table' AND name='shop_product_tags'"
        )
        if cursor.fetchone():
            # Копируем все записи из старой таблицы в новую
            cursor.execute("SELECT product_id, tag_id FROM shop_product_tags")
            rows = cursor.fetchall()
            for product_id, tag_id in rows:
                cursor.execute(
                    "INSERT OR IGNORE INTO shop_producttag "
                    "(product_id, tag_id, added_at) VALUES (?, ?, ?)",
                    [product_id, tag_id, now],
                )


class Migration(migrations.Migration):
    dependencies = [
        ("shop", "0002_alter_review_options"),
    ]

    operations = [
        # ── 1. Обновляем мета-опции Category (добавляем ordering) ──────────
        migrations.AlterModelOptions(
            name="category",
            options={
                "ordering": ["name"],
                "verbose_name": "Категория",
                "verbose_name_plural": "Категории",
            },
        ),
        # ── 2. brand теперь blank=True ──────────────────────────────────────
        migrations.AlterField(
            model_name="product",
            name="brand",
            field=models.ForeignKey(
                blank=True,
                null=True,
                on_delete=django.db.models.deletion.SET_NULL,
                related_name="products",
                to="shop.brand",
                verbose_name="Бренд",
            ),
        ),
        # ── 3. category теперь blank=True ───────────────────────────────────
        migrations.AlterField(
            model_name="product",
            name="category",
            field=models.ForeignKey(
                blank=True,
                null=True,
                on_delete=django.db.models.deletion.SET_NULL,
                related_name="products",
                to="shop.category",
                verbose_name="Категория",
            ),
        ),
        # ── 4. review.customer теперь blank=True ────────────────────────────
        migrations.AlterField(
            model_name="review",
            name="customer",
            field=models.ForeignKey(
                blank=True,
                null=True,
                on_delete=django.db.models.deletion.SET_NULL,
                related_name="reviews",
                to="shop.customer",
                verbose_name="Покупатель",
            ),
        ),
        # ── 5. Создаём новую модель ProductTag (таблицу shop_producttag) ────
        migrations.CreateModel(
            name="ProductTag",
            fields=[
                (
                    "id",
                    models.BigAutoField(
                        auto_created=True,
                        primary_key=True,
                        serialize=False,
                        verbose_name="ID",
                    ),
                ),
                (
                    "added_at",
                    models.DateTimeField(
                        auto_now_add=True, verbose_name="Дата добавления тега"
                    ),
                ),
                (
                    "product",
                    models.ForeignKey(
                        on_delete=django.db.models.deletion.CASCADE,
                        related_name="product_tags",
                        to="shop.product",
                        verbose_name="Товар",
                    ),
                ),
                (
                    "tag",
                    models.ForeignKey(
                        on_delete=django.db.models.deletion.CASCADE,
                        related_name="product_tags",
                        to="shop.tag",
                        verbose_name="Тег",
                    ),
                ),
            ],
            options={
                "verbose_name": "Тег товара",
                "verbose_name_plural": "Теги товаров",
                "unique_together": {("product", "tag")},
            },
        ),
        # ── 6. Копируем данные из старой таблицы в новую ───────────────────
        migrations.RunPython(
            code=copy_tags_to_through_table,
            reverse_code=migrations.RunPython.noop,
        ),
        # ── 7. Переключаем tags на through=ProductTag ───────────────────────
        # SeparateDatabaseAndState позволяет разделить:
        #   - что происходит в БД (DROP старой таблицы)
        #   - что Django думает о состоянии поля (AlterField с through=)
        migrations.SeparateDatabaseAndState(
            database_operations=[
                # Удаляем старую неявную M2M-таблицу
                migrations.RunSQL(
                    sql="DROP TABLE IF EXISTS shop_product_tags;",
                    reverse_sql="",
                ),
            ],
            state_operations=[
                # Обновляем состояние Django: теперь tags использует through=
                migrations.AlterField(
                    model_name="product",
                    name="tags",
                    field=models.ManyToManyField(
                        blank=True,
                        through="shop.ProductTag",
                        through_fields=("product", "tag"),
                        to="shop.tag",
                        verbose_name="Теги",
                    ),
                ),
            ],
        ),
    ]

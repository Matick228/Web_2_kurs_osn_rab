/*
 * supplier_hint.js
 * Подключается через class Media в SupplierForm:
 *   class Media:
 *       js = ("shop/js/supplier_hint.js",)
 *
 * Django вставляет этот файл через {{ form.media }} в шаблоне.
 * Демонстрирует, что JS из class Media реально выполняется.
 */

document.addEventListener("DOMContentLoaded", function () {
    // Добавляем подсказку к полю website (URLField)
    const websiteInput = document.querySelector('input[name="website"]');
    if (websiteInput) {
        websiteInput.addEventListener("focus", function () {
            if (!this.value) {
                this.value = "https://";
            }
        });
        websiteInput.addEventListener("blur", function () {
            if (this.value === "https://") {
                this.value = "";
            }
        });
    }

    // Подсказка к полю document (FileField)
    const docInput = document.querySelector('input[name="document"]');
    if (docInput) {
        docInput.addEventListener("change", function () {
            const file = this.files[0];
            if (file) {
                console.log(
                    "[class Media JS] Выбран файл:",
                    file.name,
                    "| Размер:",
                    (file.size / 1024).toFixed(1) + " KB"
                );
            }
        });
    }

    console.log("[class Media JS] supplier_hint.js загружен успешно ✅");
});

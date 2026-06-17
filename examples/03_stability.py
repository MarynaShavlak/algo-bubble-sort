"""Приклад 3 — стабільність на масиві з дублікатами.

Бульбашкове сортування **стабільне**: рівні елементи ніколи не міняються
місцями, бо умова обміну строга (``>``, а не ``>=``). Щоб це побачити, беремо
«мічені» дублікати — кожна копія рівного значення має підрядковий номер
(``3₁``, ``3₂``, ``3₃``), що показує її початкове місце. Після сортування рівні
ключі мусять зберегти той самий порядок підписів.

Усі рисунки зберігаються в ``docs/images/``.

Запуск:  ``python examples/03_stability.py``      (українською → docs/images/)
         ``python examples/03_stability.py en``   (англійською → docs/images/en/)
"""

# _common ПЕРШИМ: налаштовує Agg, sys.path і мову до імпорту matplotlib.pyplot
from _common import print_saved_location, save_figure
from _arrays import DUPLICATES

from bubble_sort.core import bubble_sort_steps  # noqa: E402
from bubble_sort.i18n import t  # noqa: E402
from bubble_sort.visualization import (  # noqa: E402
    array_str,
    configure_style,
    draw_array,
    draw_evolution,
    draw_result,
)

EXAMPLE = DUPLICATES


def _is_stable(items) -> bool:
    """Серед рівних ключів номери копій ідуть зростанням → порядок збережено."""
    by_key: dict = {}
    for value, copy_no in items:
        prev = by_key.get(value)
        if prev is not None and copy_no < prev:
            return False
        by_key[value] = copy_no
    return True


def main() -> None:
    configure_style()
    key, label = EXAMPLE.key, EXAMPLE.label

    result, events = bubble_sort_steps(EXAMPLE.data, key=key)
    assert _is_stable(result), "сортування виявилося нестабільним!"

    print(t("Стабільність на масиві з дублікатами"))
    print(t("Вхід (підписи показують початковий порядок рівних ключів):"),
          array_str(EXAMPLE.data, label=label, key=key))
    print(t("Вихід (рівні ключі зберегли початковий порядок):"),
          array_str(result, label=label, key=key))
    print(t("Стабільно ✓: серед рівних ключів порядок підписів не змінився."))
    print()

    # 1) нейтральний масив із міченими дублікатами
    save_figure(draw_array(EXAMPLE.data, key=key, label=label,
                           title=t("Стабільність на масиві з дублікатами")),
                "array_duplicates.png")

    # 2) еволюція по проходах
    save_figure(draw_evolution(events,
                               t("Еволюція: масив після кожного проходу"),
                               key=key, label=label),
                "evolution_duplicates.png")

    # 3) підсумок: відсортований масив (рівні ключі — у початковому порядку)
    save_figure(draw_result(events, key=key, label=label), "result_duplicates.png")

    print_saved_location()


if __name__ == "__main__":
    main()

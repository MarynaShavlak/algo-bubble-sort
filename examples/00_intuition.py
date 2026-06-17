"""Приклад 0 — інтуїція бульбашкового сортування.

Ілюстрації для розділу «Інтуїція» README: що взагалі робить метод (порівнюємо
сусідні елементи й міняємо місцями, якщо вони стоять неправильно) і чому він
зветься «бульбашковим» (за один прохід найбільший елемент «спливає» в кінець).
Усі рисунки зберігаються в ``docs/images/``.

Запуск:  ``python examples/00_intuition.py``      (українською → docs/images/)
         ``python examples/00_intuition.py en``   (англійською → docs/images/en/)
"""

# _common ПЕРШИМ: налаштовує Agg, sys.path і мову до імпорту matplotlib.pyplot
from _common import print_saved_location, save_figure
from _arrays import INTRO

from bubble_sort.i18n import t  # noqa: E402
from bubble_sort.visualization import (  # noqa: E402
    configure_style,
    draw_array,
    draw_bubble_idea,
)


def main() -> None:
    configure_style()
    arr = INTRO.data

    # 1) нейтральний масив — стовпчики як значення елементів
    save_figure(draw_array(arr), "array_intro.png")

    # 2) один прохід: найбільший елемент «спливає» в кінець (старт → після проходу 0)
    save_figure(draw_bubble_idea(arr), "bubble_idea.png")

    print(t("Збережено рисунки інтуїції: масив і один прохід («спливання»)."))
    print_saved_location()


if __name__ == "__main__":
    main()

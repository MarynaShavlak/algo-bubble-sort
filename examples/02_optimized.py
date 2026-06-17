"""Приклад 2 — оптимізація (прапорець ``swapped``), найкращий і гірший випадки.

* **Найкращий випадок** — уже відсортований масив: оптимізована версія робить
  лише **один прохід** без обмінів і достроково виходить (:math:`O(n)`), тоді як
  наївна марно «прокручує» решту проходів.
* **Гірший випадок** — зворотно відсортований масив: максимум обмінів, і рання
  зупинка тут не допомагає (:math:`O(n^2)` у будь-якому разі).

Друкує лічильники обох версій (саме вони — у README) і малює еволюцію по
проходах для обох випадків та графік складності :math:`n^2` проти
:math:`n\\log n`. Усі рисунки зберігаються в ``docs/images/``.

Запуск:  ``python examples/02_optimized.py``      (українською → docs/images/)
         ``python examples/02_optimized.py en``   (англійською → docs/images/en/)
"""

# _common ПЕРШИМ: налаштовує Agg, sys.path і мову до імпорту matplotlib.pyplot
from _common import print_saved_location, save_figure
from _arrays import REVERSED, SORTED

from bubble_sort.core import bubble_sort_steps, count_operations  # noqa: E402
from bubble_sort.i18n import t  # noqa: E402
from bubble_sort.visualization import (  # noqa: E402
    array_str,
    configure_style,
    draw_evolution,
    draw_growth,
)


def main() -> None:
    configure_style()

    # --- найкращий випадок: уже відсортований масив -------------------------
    naive = count_operations(SORTED.data)
    opt = count_operations(SORTED.data, optimized=True)
    print(t("Найкращий випадок — вже відсортований масив {arr}").format(
        arr=array_str(SORTED.data)))
    print(t("  наївна: {c} порівнянь, {s} обмінів").format(
        c=naive["comparisons"], s=naive["swaps"]))
    print(t("  оптимізована: {c} порівнянь, {s} обмінів, {p} прохід(и)").format(
        c=opt["comparisons"], s=opt["swaps"], p=opt["passes"]))
    print(t("Рання зупинка економить {d} порівнянь на вже відсортованому вході.").format(
        d=naive["comparisons"] - opt["comparisons"]))
    print()

    # еволюція оптимізованої версії: один прохід без обмінів → рання зупинка
    _, sorted_events = bubble_sort_steps(SORTED.data, optimized=True)
    save_figure(draw_evolution(sorted_events,
                               t("Найкращий випадок — вже відсортований масив {arr}").format(
                                   arr=array_str(SORTED.data))),
                "evolution_sorted.png")

    # --- гірший випадок: зворотно відсортований масив -----------------------
    rnaive = count_operations(REVERSED.data)
    ropt = count_operations(REVERSED.data, optimized=True)
    print(t("Гірший випадок — зворотно відсортований масив {arr}").format(
        arr=array_str(REVERSED.data)))
    print(t("  наївна: {c} порівнянь, {s} обмінів").format(
        c=rnaive["comparisons"], s=rnaive["swaps"]))
    print(t("  оптимізована: {c} порівнянь, {s} обмінів, {p} прохід(и)").format(
        c=ropt["comparisons"], s=ropt["swaps"], p=ropt["passes"]))
    print(t("На зворотному вході оптимізація не допомагає: {c} порівнянь у будь-якому разі.").format(
        c=rnaive["comparisons"]))
    print()

    # еволюція наївної версії: кожен прохід повний обмінів (максимум роботи)
    _, rev_events = bubble_sort_steps(REVERSED.data)
    save_figure(draw_evolution(rev_events,
                               t("Гірший випадок — зворотно відсортований масив {arr}").format(
                                   arr=array_str(REVERSED.data))),
                "evolution_reversed.png")

    # --- графік складності: n² проти n·log n --------------------------------
    save_figure(draw_growth(n_max=32), "growth.png")

    print_saved_location()


if __name__ == "__main__":
    main()

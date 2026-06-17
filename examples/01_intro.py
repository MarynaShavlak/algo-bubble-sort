"""Приклад 1 — основний масив ``[5, 1, 4, 2, 8, 3]``.

Відтворює весь покроковий розбір із README: сам масив, кадри кожного порівняння
першого проходу (найбільший елемент «спливає» в кінець), зведену сітку еволюції
по проходах і підсумковий рисунок. Друкує повне трасування (саме воно дослівно
наведене в README). Усі рисунки зберігаються в ``docs/images/``.

Запуск:  ``python examples/01_intro.py``      (українською → docs/images/)
         ``python examples/01_intro.py en``   (англійською → docs/images/en/)
"""

# _common ПЕРШИМ: налаштовує Agg, sys.path і мову до імпорту matplotlib.pyplot
from _common import print_saved_location, save_figure
from _arrays import INTRO

from bubble_sort.core import bubble_sort, bubble_sort_optimized, bubble_sort_steps  # noqa: E402
from bubble_sort.i18n import t  # noqa: E402
from bubble_sort.visualization import (  # noqa: E402
    array_str,
    configure_style,
    draw_bubble_step,
    draw_evolution,
    draw_result,
    format_value,
    print_result,
    step_caption,
)

EXAMPLE = INTRO


def print_trace(events) -> None:
    """Друкує покрокове трасування за проходами (саме воно — у README)."""
    print(t("Покроковий розбір масиву {arr}").format(arr=array_str(EXAMPLE.data)))
    print()
    n_passes = max(e["i"] for e in events if e["kind"] == "pass_end") + 1
    for i in range(n_passes):
        print(t("Прохід i = {i}").format(i=i))
        for e in events:
            if e["kind"] == "compare" and e["i"] == i:
                print(f"  j={e['j']}: {step_caption(e)}")
        pe = next(e for e in events if e["kind"] == "pass_end" and e["i"] == i)
        locked = int(pe["locked"])
        swaps_here = sum(1 for e in events
                         if e["kind"] == "compare" and e["i"] == i and e["swapped"])
        print(t("  → масив після проходу: {arr};  обмінів: {s};  «спливло»: {v} (індекс {p})").format(
            arr=array_str(pe["array"]), s=swaps_here,
            v=format_value(pe["array"][locked]), p=locked))
        print()


def main() -> None:
    configure_style()
    arr = EXAMPLE.data
    max_value = max(arr)

    # 1) алгоритм із журналом подій (наївна версія — як у конспекті)
    _, events = bubble_sort_steps(arr)
    comparisons = events[-1]["comparisons"]
    swaps = events[-1]["swaps"]
    passes = sum(1 for e in events if e["kind"] == "pass_end")
    print(t("Журнал: {n} подій ({k} порівнянь, {sw} обмінів, {p} проходів).").format(
        n=len(events), k=comparisons, sw=swaps, p=passes))
    print()

    # 2) повне трасування по проходах (саме воно дослівно наведене в README)
    print_trace(events)

    # 3) кадри кожного порівняння першого проходу: 8 «спливає» в кінець
    pass0 = [e for e in events if e["kind"] == "compare" and e["i"] == 0]
    for k, e in enumerate(pass0):
        save_figure(draw_bubble_step(e, max_value=max_value), f"step_intro_{k}.png")

    # 4) зведена сітка еволюції по проходах
    save_figure(draw_evolution(events, t("Еволюція: масив після кожного проходу")),
                "evolution_intro.png")

    # 5) підсумковий рисунок: відсортований масив + статистика
    save_figure(draw_result(events), "result_intro.png")

    # 6) підсумок у консоль (вхід / вихід / лічильники)
    print_result(events)

    # 7) звірка: наївна й оптимізована версії == вбудований sorted()
    expected = sorted(arr)
    assert bubble_sort(list(arr)) == expected
    assert bubble_sort_optimized(list(arr)) == expected
    print()
    print(t("Звірка: наївна та оптимізована версії дають той самий результат, що й sorted() ✓"))

    print_saved_location()


if __name__ == "__main__":
    main()

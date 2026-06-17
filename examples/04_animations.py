"""Приклад 4 — GIF/MP4-анімації для README.

Показує АЛГОРИТМ У РУСІ там, де статичний кадр поступається. Статичні рисунки
(``.png``) генерують приклади 00–03; тут — лише анімації (по одному кадру на
кожну подію журналу: порівняння, обмін, кінець проходу).

1. ``sort_intro`` — основний масив сортується порівняння за порівнянням
   (видно, як пара «бігає» масивом, обміни червоні, зелений «хвіст» росте);
2. ``sort_reversed`` — гірший випадок: кожне порівняння дає обмін;
3. ``sort_sorted`` — найкращий випадок (оптимізована версія): один прохід без
   обмінів → рання зупинка.

Запуск:  ``python examples/04_animations.py``      (uk → docs/images/)
         ``python examples/04_animations.py en``   (en → docs/images/en/)
"""

# _common ПЕРШИМ: налаштовує Agg, sys.path і мову до імпорту matplotlib.pyplot
from _common import print_saved_location, save_anim
from _arrays import INTRO, REVERSED, SORTED

from bubble_sort.core import bubble_sort_steps  # noqa: E402
from bubble_sort.i18n import t  # noqa: E402
from bubble_sort.visualization import configure_style, draw_bubble_step  # noqa: E402

# Тривалість кадру за типом події (мс): обміни й межі проходів тримаємо довше.
_DUR = {"init": 1300, "compare_keep": 700, "compare_swap": 1050,
        "pass_end": 1500, "early_stop": 1800, "final": 2600}


def _duration(event) -> int:
    kind = event["kind"]
    if kind == "compare":
        return _DUR["compare_swap"] if event["swapped"] else _DUR["compare_keep"]
    return _DUR.get(kind, 800)


def animate_sort(example, name: str, *, optimized: bool = False) -> None:
    """GIF/MP4: кадр головного кроку на кожну подію журналу."""
    key, label = example.key, example.label
    _, events = bubble_sort_steps(example.data, optimized=optimized, key=key)
    max_value = max(float((key or (lambda x: x))(x)) for x in example.data)
    figures = [draw_bubble_step(e, key=key, label=label, max_value=max_value)
               for e in events]
    durations = [_duration(e) for e in events]
    save_anim(figures, name, durations)
    print(t("  {name}: {n} кадрів").format(name=name, n=len(figures)))


def main() -> None:
    configure_style()
    print(t("Генерую GIF/MP4-анімації…"))

    # імена — БЕЗ розширення: save_anim сам додасть .gif (+ .mp4 за наявності ffmpeg)
    animate_sort(INTRO, "sort_intro")                       # основний масив
    animate_sort(REVERSED, "sort_reversed")                 # гірший випадок
    animate_sort(SORTED, "sort_sorted", optimized=True)     # найкращий випадок

    print_saved_location()


if __name__ == "__main__":
    main()

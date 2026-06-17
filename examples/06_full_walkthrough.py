"""Приклад 6 — ПОВНЕ покрокове трасування основного масиву `[5, 1, 4, 2, 8, 3]`.

На відміну від прикладу 05 (де панелі «код ↔ масив» зведено в одну сітку), тут
кожен кадр зберігається **окремим зображенням** і супроводжується детальним
текстовим поясненням. Для наївної версії на `INTRO` це рівно **22 кадри**:
старт (1) + 15 порівнянь + 5 кінців проходу + результат (1).

Окрім картинок, приклад САМ генерує markdown-фрагмент усіх 22 кроків і вставляє
його в README між маркерами ``<!-- WALKTHROUGH:START -->`` і
``<!-- WALKTHROUGH:END -->`` (для ``uk`` — у ``README.md``, для ``en`` — у
``README.en.md``). Усі числа (лічильники, значення, індекси) беруться з журналу
подій :func:`bubble_sort.core.bubble_sort_steps` — **єдиного джерела правди**;
повторний запуск дає байтово той самий результат.

Запуск:  ``python examples/06_full_walkthrough.py``      (uk → docs/images/walkthrough/)
         ``python examples/06_full_walkthrough.py en``   (en → docs/images/en/walkthrough/)
"""

# _common ПЕРШИМ: налаштовує Agg, sys.path і мову до імпорту matplotlib.pyplot
from _common import IMG_DIR, LANG, print_saved_location, save_figure

import os

import matplotlib.pyplot as plt  # noqa: E402

from _arrays import INTRO  # noqa: E402

from bubble_sort.core import bubble_sort_steps  # noqa: E402
from bubble_sort.visualization import array_str, configure_style, format_value  # noqa: E402
from bubble_sort.walkthrough import build_steps, render_code_step  # noqa: E402

EXAMPLE = INTRO
_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
_SUBDIR = "walkthrough"
# Префікс шляху до зображень у README (залежить від мови).
_IMG_PREFIX = ("docs/images/en/" if LANG == "en" else "docs/images/") + _SUBDIR + "/"
_README = "README.en.md" if LANG == "en" else "README.md"
_START, _END = "<!-- WALKTHROUGH:START -->", "<!-- WALKTHROUGH:END -->"

# Текстові шаблони пояснень — окремо для кожної мови (по обидва переклади тут,
# тож блок повністю самодостатній і байтово-стабільний). Підписи зображень
# (alt) беруться з title знімка, який build_steps уже переклав поточною мовою.
_TEXT = {
    "uk": {
        "step": "Крок",
        "generating": "Генерую повне покрокове трасування «код ↔ масив»…",
        "saved": "  збережено {n} кадрів у {sub}",
        "readme": "  README-блок ({doc}) оновлено між маркерами WALKTHROUGH.",
        "init": (
            "Початковий масив `{arr}`. Висота стовпчика — це значення елемента, "
            "число під ним — індекс. Усі стовпчики сіро-сині — масив ще не "
            "впорядкований. У коді підсвічено `n = len(lst)` і вхід у цикл проходів."
        ),
        "swap": (
            "Прохід `i = {i}`, `j = {j}`. Порівнюємо `a[{j}] = {l}` і `a[{j1}] = {r}`. "
            "Оскільки `{l} > {r}`, пара стоїть неправильно — міняємо їх місцями "
            "(червоні стовпчики, стрілка ↔). У коді підсвічено рядок обміну "
            "`lst[j], lst[j+1] = lst[j+1], lst[j]`. Після кроку: порівнянь — {cmp}, "
            "обмінів — {swp}."
        ),
        "keep": (
            "Прохід `i = {i}`, `j = {j}`. Порівнюємо `a[{j}] = {l}` і `a[{j1}] = {r}`. "
            "Оскільки `{l} ≤ {r}`, пара вже стоїть правильно — лишаємо як є "
            "(бурштинові стовпчики). Підсвічено перевірку `if lst[j] > lst[j+1]` "
            "(умова хибна). Порівнянь — {cmp}, обмінів — {swp}."
        ),
        "pass": (
            "Кінець проходу `i = {i}`. Найбільший із решти елементів «сплив» на "
            "індекс {locked}: значення {v} стало на своє фінальне місце, зелений "
            "«хвіст» виріс на один. Тому внутрішній цикл наступного проходу буде на "
            "один коротший (межа `n-i-1`). Підсвічено рядок зовнішнього циклу `for i …`."
        ),
        "final": (
            "Результат: масив відсортовано — `{arr}`. Усього {cmp} порівнянь і {swp} "
            "обмінів за {passes} проходи(-ів). Підсвічено `return lst`."
        ),
    },
    "en": {
        "step": "Step",
        "generating": "Generating the full step-by-step code ↔ array trace…",
        "saved": "  saved {n} frames to {sub}",
        "readme": "  README block ({doc}) updated between the WALKTHROUGH markers.",
        "init": (
            "The initial array `{arr}`. A bar's height is the element's value, the "
            "number below it is the index. All bars are slate — the array is not "
            "ordered yet. In the code, `n = len(lst)` and the entry into the pass "
            "loop are highlighted."
        ),
        "swap": (
            "Pass `i = {i}`, `j = {j}`. We compare `a[{j}] = {l}` and `a[{j1}] = {r}`. "
            "Since `{l} > {r}`, the pair is in the wrong order — we swap them "
            "(red bars, the ↔ arrow). In the code, the swap line "
            "`lst[j], lst[j+1] = lst[j+1], lst[j]` is highlighted. After the step: "
            "comparisons — {cmp}, swaps — {swp}."
        ),
        "keep": (
            "Pass `i = {i}`, `j = {j}`. We compare `a[{j}] = {l}` and `a[{j1}] = {r}`. "
            "Since `{l} ≤ {r}`, the pair is already in order — we leave it as is "
            "(amber bars). The check `if lst[j] > lst[j+1]` is highlighted "
            "(the condition is false). Comparisons — {cmp}, swaps — {swp}."
        ),
        "pass": (
            "End of pass `i = {i}`. The largest of the remaining elements bubbled up "
            "to index {locked}: the value {v} reached its final spot, and the green "
            "tail grew by one. So the inner loop of the next pass will be one shorter "
            "(the bound `n-i-1`). The outer-loop line `for i …` is highlighted."
        ),
        "final": (
            "Result: the array is sorted — `{arr}`. In total {cmp} comparisons and "
            "{swp} swaps over {passes} pass(es). `return lst` is highlighted."
        ),
    },
}
T = _TEXT[LANG]


def explain(step: dict, passes: int) -> str:
    """Текстове пояснення кадру — усі числа з події журналу (`step['event']`)."""
    kind, ev = step["kind"], step["event"]
    if kind == "init":
        return T["init"].format(arr=array_str(ev["array"]))
    if kind in ("swap", "keep"):
        j = int(ev["j"])
        return T[kind].format(
            i=ev["i"], j=j, j1=j + 1,
            l=format_value(ev["left"]), r=format_value(ev["right"]),
            cmp=ev["comparisons"], swp=ev["swaps"])
    if kind == "pass":
        locked = int(ev["locked"])
        return T["pass"].format(
            i=ev["i"], locked=locked, v=format_value(ev["array"][locked]))
    return T["final"].format(
        arr=array_str(ev["array"]), cmp=ev["comparisons"], swp=ev["swaps"],
        passes=passes)


def build_markdown(frames: list, passes: int) -> str:
    """Markdown-фрагмент усіх кадрів: підзаголовок + зображення + пояснення."""
    parts = []
    for nn, step in enumerate(frames):
        img = f"{_IMG_PREFIX}step_{nn:02d}.png"
        alt = step["title"]
        parts.append(
            f"#### {T['step']} {nn:02d}\n\n"
            f"![{alt}]({img})\n\n"
            f"{explain(step, passes)}")
    return "\n\n".join(parts) + "\n"


def update_readme(block: str) -> str:
    """Ідемпотентно вставляє ``block`` між маркерами WALKTHROUGH у README."""
    path = os.path.join(_ROOT, _README)
    with open(path, encoding="utf-8") as fh:
        text = fh.read()
    if _START not in text or _END not in text:
        raise SystemExit(f"маркери {_START}/{_END} не знайдено у {_README}")
    head = text.split(_START, 1)[0]
    tail = text.split(_END, 1)[1]
    new_text = f"{head}{_START}\n\n{block}\n{_END}{tail}"
    if new_text != text:                      # не торкаємось файлу, якщо нічого не змінилось
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(new_text)
    return path


def main() -> None:
    configure_style()
    print(T["generating"])

    arr = EXAMPLE.data
    max_value = max(arr)

    # журнал подій — єдине джерело правди; з нього ж build_steps робить знімки
    _, events = bubble_sort_steps(arr)
    steps = build_steps(arr)

    # лишаємо все, КРІМ кадрів «перевірка» (test): init + swap/keep + pass + final
    frames = [s for s in steps if s["kind"] != "test"]
    assert len(frames) == 22, (
        f"очікували 22 кадри (старт + 15 порівнянь + 5 кінців проходу + результат), "
        f"отримали {len(frames)}")

    # порядок кадрів мусить точно повторювати порядок подій журналу
    expected = ["init"]
    for e in events[1:]:
        if e["kind"] == "compare":
            expected.append("swap" if e["swapped"] else "keep")
        elif e["kind"] in ("pass_end", "early_stop"):
            expected.append("pass")
    expected.append("final")
    assert [f["kind"] for f in frames] == expected, \
        "порядок кадрів не збігається з порядком подій журналу"

    passes = sum(1 for f in frames if f["kind"] == "pass")

    # 1) кожен кадр — окремим файлом docs/images[/en]/walkthrough/step_NN.png
    for nn, step in enumerate(frames):
        fig = render_code_step(step, max_value=max_value)
        save_figure(fig, f"{_SUBDIR}/step_{nn:02d}.png")
        plt.close(fig)
    print(T["saved"].format(n=len(frames), sub=os.path.join(_SUBDIR, "")))

    # 2) авто-генерація README-блоку (ідемпотентно, між маркерами)
    block = build_markdown(frames, passes)
    update_readme(block)
    print(T["readme"].format(doc=_README))

    print_saved_location()


if __name__ == "__main__":
    main()

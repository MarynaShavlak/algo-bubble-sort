# -*- coding: utf-8 -*-
"""Покрокова візуалізація «код ↔ масив» для бульбашкового сортування.

Кожен крок — це рядок із двох панелей: **ліворуч фрагмент коду з підсвіченими
активними рядками**, праворуч — **масив стовпчиків** саме в цей момент. Колір
рядка коду кодує, що відбувається: 🟡 рядок виконується зараз (цикл / перевірка
умови ``if a[j] > a[j+1]``), 🔴 спрацювала гілка обміну (умова істинна — пара
міняється місцями), 🟢 завершальний стан (масив відсортовано).

Три незалежні блоки + композитор:

* **журнал** (:func:`build_steps`) — переганяє журнал подій
  :func:`bubble_sort.core.bubble_sort_steps` у список **незмінних знімків** із
  мапою підсвічування та готовими аргументами панелі масиву; знає алгоритм,
  нічого не малює;
* **кодова панель** (:func:`draw_code_panel`) — малює :data:`CODE` і підсвічує
  рядки за мапою ``{індекс: колір}`` зі знімка; нічого не знає про алгоритм;
* **панель масиву** — повторно використовуємо
  :func:`bubble_sort.visualization.draw_array_state`;
* **композитор** (:func:`render_code_step`, :func:`draw_code_walkthrough_grid`) —
  складає панелі в одну фігуру / у високу сітку.

Кожне порівняння дає **два знімки**: «перевіряємо a[j] > a[j+1]?» (інтрига) та
«гілка спрацювала» (обмін / лишаємо). Статична сітка показує лише розв'язки
(:func:`pick_illustrative`), повна анімація — обидва.

Двомовність: увесь видимий текст через :func:`bubble_sort.i18n.t`; кольори —
зі :mod:`bubble_sort.style`. Сам код (:data:`CODE`) — мовно-нейтральний.
"""

from __future__ import annotations

from typing import Callable, Dict, List, Optional, Sequence

import matplotlib.pyplot as plt
from matplotlib.patches import Patch, Rectangle

from .core import bubble_sort_steps
from .i18n import t
from .style import (
    GREEN_TXT,
    HL_ACTIVE,
    HL_DONE,
    HL_SWAP,
    SWAP_COLOR,
    TEXT_DARK,
    TEXT_FORMULA,
)
from .visualization import draw_array_state, format_value

__all__ = [
    "CODE",
    "build_steps",
    "pick_illustrative",
    "draw_code_panel",
    "render_code_step",
    "draw_code_walkthrough_grid",
    "code_legend_handles",
]

Key = Callable[[object], float]
Label = Callable[[object], str]

# ---------------------------------------------------------------------------
# «Код як дані»: один елемент списку = один рядок коду. Індекси СТАБІЛЬНІ — саме
# на них посилається мапа підсвічування `hl`. Дослівно повторює базову
# реалізацію `core.bubble_sort` (форматування — як у конспекті: `n-1`, `n-i-1`).
# ---------------------------------------------------------------------------
CODE: List[str] = [
    "def bubble_sort(lst):",                            # 0
    "    n = len(lst)",                                 # 1
    "    for i in range(0, n-1):",                      # 2  ← зовнішній цикл: проходи
    "        for j in range(0, n-i-1):",                # 3  ← внутрішній цикл: сусідні пари
    "            if lst[j] > lst[j+1]:",                # 4  ← перевірка (гілка)
    "                lst[j], lst[j+1] = lst[j+1], lst[j]",  # 5  ← гілка «обмін»
    "    return lst",                                   # 6
]

# Семантичні набори рядків для `hl` (значення — кольори зі style.py):
_HL_INIT = {1: HL_ACTIVE, 2: HL_ACTIVE}                 # n = len; заходимо в цикл проходів
_HL_TEST = {3: HL_ACTIVE, 4: HL_ACTIVE}                 # внутрішній цикл + перевірка умови
_HL_SWAP = {3: HL_ACTIVE, 4: HL_ACTIVE, 5: HL_SWAP}     # умова істинна → обмін
_HL_KEEP = {3: HL_ACTIVE, 4: HL_ACTIVE}                 # умова хибна → лишаємо
_HL_PASS = {2: HL_ACTIVE}                               # кінець проходу: крок зовнішнього циклу
_HL_DONE = {6: HL_DONE}                                 # цикли завершилися → return


# ---------------------------------------------------------------------------
# Блок 1 — журнал кроків (знімки НЕЗМІННІ: складаємо з копій подій core)
# ---------------------------------------------------------------------------
def build_steps(
    array: Sequence,
    *,
    optimized: bool = False,
    key: Optional[Key] = None,
    label: Optional[Label] = None,
) -> List[Dict]:
    """Журнал знімків «код ↔ масив» для покрокових панелей.

    Кожне порівняння розгортається у два знімки: ``test`` (перевіряємо умову —
    пара бурштинова) і ``swap``/``keep`` (гілка спрацювала). Між проходами —
    ``pass`` (елемент став на місце), на початку — ``init``, наприкінці —
    ``final``. Кожен знімок містить готові аргументи для
    :func:`visualization.draw_array_state` (``array_args``), а також **сиру
    подію** журналу :func:`bubble_sort.core.bubble_sort_steps` під ключем
    ``event`` — щоб картинка й текстове пояснення йшли з одного списку (поля
    ``i``, ``j``, ``left``, ``right``, ``comparisons``, ``swaps``, ``locked``).
    """
    _, events = bubble_sort_steps(array, optimized=optimized, key=key)
    steps: List[Dict] = []

    init = events[0]
    steps.append({
        "kind": "init",
        "event": init,
        "hl": dict(_HL_INIT),
        "title": t("Старт: масив як на вході"),
        "caption": "",
        "array_args": dict(array=init["array"], active=(), swap=False,
                           sorted_from=init["sorted_from"]),
    })

    for event in events[1:]:
        kind = event["kind"]
        if kind == "compare":
            j = int(event["j"])
            l, r = format_value(event["left"]), format_value(event["right"])
            # 1) перевірка: стан ДО можливого обміну, пара у фокусі
            steps.append({
                "kind": "test",
                "event": event,
                "hl": dict(_HL_TEST),
                "title": t("Прохід {i}, j={j}: порівнюємо a[{j}] і a[{j1}]").format(
                    i=event["i"], j=j, j1=j + 1),
                "caption": t("a[{j}] > a[{j1}]?  ({l} > {r})").format(
                    j=j, j1=j + 1, l=l, r=r),
                "array_args": dict(array=event["before"], active=(j, j + 1),
                                   swap=False, sorted_from=event["sorted_from"]),
            })
            # 2) гілка спрацювала: стан ПІСЛЯ
            if event["swapped"]:
                steps.append({
                    "kind": "swap",
                    "event": event,
                    "hl": dict(_HL_SWAP),
                    "title": t("Прохід {i}, j={j}: порівнюємо a[{j}] і a[{j1}]").format(
                        i=event["i"], j=j, j1=j + 1),
                    "caption": t("{l} > {r} — істина → міняємо місцями ✔").format(l=l, r=r),
                    "array_args": dict(array=event["array"], active=(j, j + 1),
                                       swap=True, sorted_from=event["sorted_from"]),
                })
            else:
                steps.append({
                    "kind": "keep",
                    "event": event,
                    "hl": dict(_HL_KEEP),
                    "title": t("Прохід {i}, j={j}: порівнюємо a[{j}] і a[{j1}]").format(
                        i=event["i"], j=j, j1=j + 1),
                    "caption": t("{l} ≤ {r} — хибність → лишаємо як є").format(l=l, r=r),
                    "array_args": dict(array=event["array"], active=(j, j + 1),
                                       swap=False, sorted_from=event["sorted_from"]),
                })
        elif kind == "pass_end":
            locked = int(event["locked"])
            val = format_value(event["array"][locked])
            steps.append({
                "kind": "pass",
                "event": event,
                "hl": dict(_HL_PASS),
                "title": t("Прохід {i} завершено").format(i=event["i"]),
                "caption": t("{v} стало на фінальне місце (індекс {p})").format(
                    v=val, p=locked),
                "array_args": dict(array=event["array"], active=(), swap=False,
                                   sorted_from=event["sorted_from"]),
            })
        elif kind == "early_stop":
            steps.append({
                "kind": "pass",
                "event": event,
                "hl": dict(_HL_DONE),
                "title": t("Прохід {i} завершено").format(i=event["i"]),
                "caption": t("рання зупинка: за прохід не було обмінів"),
                "array_args": dict(array=event["array"], active=(), swap=False,
                                   sorted_from=0),
            })

    last = events[-1]
    steps.append({
        "kind": "final",
        "event": last,
        "hl": dict(_HL_DONE),
        "title": t("Готово"),
        "caption": t("масив відсортовано за {c} порівнянь і {s} обмінів").format(
            c=last["comparisons"], s=last["swaps"]),
        "array_args": dict(array=last["array"], active=(), swap=False, sorted_from=0),
    })
    return steps


def pick_illustrative(steps: List[Dict]) -> List[Dict]:
    """Зріз журналу для СТАТИЧНОЇ сітки: лише розв'язки, без кадрів «перевірка».

    Кадри ``test`` («інтрига» перед перевіркою) важливі в анімації, але в
    статичній сітці вони подвоювали б кожен рядок. Лишаємо ``init``, усі
    ``swap``/``keep`` (видно обидві гілки `if`) та ``final``. Межі проходів
    (``pass``) у сітку не входять — зростання зеленого «хвоста» й так видно на
    кадрах порівнянь.
    """
    return [s for s in steps if s["kind"] not in ("test", "pass")]


# ---------------------------------------------------------------------------
# Блок 2 — кодова панель (ліворуч)
# ---------------------------------------------------------------------------
def draw_code_panel(ax, highlights: Dict[int, str], code: Sequence[str] = CODE,
                    *, fontsize: float = 11.0) -> None:
    """Малює ``code`` на осі ``ax`` і підсвічує рядки за мапою ``highlights``.

    :param highlights: ``{індекс_рядка: колір_заливки}`` зі знімка журналу.
    Рендер **чистий**: та сама мапа → та сама картинка, без знання про алгоритм.
    """
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.axis("off")
    nlines = len(code)
    line_h = 1.0 / nlines
    for i, line in enumerate(code):
        y = 1.0 - (i + 0.5) * line_h
        if i in highlights:
            ax.add_patch(Rectangle((0, y - line_h * 0.46), 1, line_h * 0.92,
                                   facecolor=highlights[i], edgecolor="none", zorder=0))
        ax.text(0.02, y, line, family="monospace", fontsize=fontsize,
                va="center", ha="left", color=TEXT_DARK, zorder=2)


def code_legend_handles() -> List[Patch]:
    """Хендли легенди підсвічування коду (для ``fig.legend``)."""
    return [
        Patch(facecolor=HL_ACTIVE, edgecolor="none", label=t("активний рядок")),
        Patch(facecolor=HL_SWAP, edgecolor="none", label=t("обмін (a[j] > a[j+1])")),
        Patch(facecolor=HL_DONE, edgecolor="none", label=t("відсортовано")),
    ]


def _caption_color(kind: str) -> str:
    """Колір підпису-вердикту за типом кроку."""
    if kind == "swap":
        return SWAP_COLOR
    if kind in ("final", "pass"):
        return GREEN_TXT
    return TEXT_FORMULA


# ---------------------------------------------------------------------------
# Композитор — одна фігура на крок (анімація) + повна сітка (статика)
# ---------------------------------------------------------------------------
def render_code_step(
    step: Dict,
    *,
    key: Optional[Key] = None,
    label: Optional[Label] = None,
    max_value: Optional[float] = None,
    figsize=(11.0, 3.9),
    code: Sequence[str] = CODE,
):
    """Один крок → одна фігура ``[код | масив]`` (кадр для анімації).

    :returns: об'єкт ``Figure``.
    """
    fig, (axc, axa) = plt.subplots(
        1, 2, figsize=figsize, gridspec_kw={"width_ratios": [1.25, 1.0]})
    draw_code_panel(axc, step["hl"], code)
    draw_array_state(axa, key=key, label=label, max_value=max_value,
                     value_fs=10.5, **step["array_args"])
    axa.set_title(step["title"], fontsize=11.5)
    if step.get("caption"):
        fig.text(0.5, 0.03, step["caption"], ha="center", va="bottom",
                 fontsize=11, family="monospace", color=_caption_color(step["kind"]))
    fig.subplots_adjust(left=0.02, right=0.98, top=0.9, bottom=0.13, wspace=0.08)
    return fig


def draw_code_walkthrough_grid(
    steps: List[Dict],
    suptitle: str,
    *,
    key: Optional[Key] = None,
    label: Optional[Label] = None,
    max_value: Optional[float] = None,
    code: Sequence[str] = CODE,
    row_h: float = 3.3,
    width: float = 11.0,
    legend: bool = True,
):
    """Усі ``steps`` в ОДНІЙ високій сітці: рядок = ``[код | масив]``.

    :param steps: журнал (повний або зріз :func:`pick_illustrative`).
    :returns: об'єкт ``Figure``.
    """
    nrow = len(steps)
    fig, axes = plt.subplots(nrow, 2, figsize=(width, row_h * nrow),
                             gridspec_kw={"width_ratios": [1.25, 1.0]})
    if nrow == 1:
        axes = [axes]
    for r, step in enumerate(steps):
        axc, axa = axes[r]
        draw_code_panel(axc, step["hl"], code)
        draw_array_state(axa, key=key, label=label, max_value=max_value,
                         value_fs=10.0, **step["array_args"])
        axa.set_title(step["title"], fontsize=11)
        if step.get("caption"):
            axa.text(0.5, -0.16, step["caption"], transform=axa.transAxes,
                     ha="center", va="top", fontsize=10, family="monospace",
                     color=_caption_color(step["kind"]), clip_on=False)

    fig.suptitle(suptitle, fontsize=14, fontweight="bold")
    if legend:
        fig.legend(handles=code_legend_handles(), loc="lower center", ncol=3,
                   frameon=False, fontsize=10, bbox_to_anchor=(0.5, 0.004))
    bottom = 0.03 if legend else 0.01
    fig.tight_layout(rect=(0, bottom, 1, 0.985), h_pad=3.4)
    return fig

"""Візуалізації для навчального розбору бульбашкового сортування.

Бульбашкове сортування «живе» в одному масиві, тож центральний образ розбору —
**масив стовпчиків**: висота стовпчика дорівнює значенню елемента, а колір кодує
його роль на поточному кроці (порівнюється / щойно обміняно / уже на місці).
Усі складніші кадри збираються з однієї базової функції :func:`draw_array_state`:

* :func:`draw_array` — нейтральний масив (без стану алгоритму);
* :func:`draw_array_state` — масив у стані одного кроку (малює на переданій осі);
* :func:`draw_bubble_step` — головний кадр кроку: стовпчики + лічильники + вердикт;
* :func:`draw_evolution` — зведена сітка станів масиву після кожного проходу;
* :func:`draw_result` — підсумок: відсортований масив + статистика;
* :func:`draw_bubble_idea` — інтуїція: один прохід, найбільший елемент «спливає»;
* :func:`draw_growth` — графік складності :math:`n^2` проти :math:`n\\log n`;
* :func:`step_summary` / :func:`show_step` — текстовий підсумок кроку + кадр.

Кольорова мова (єдина для всіх візуалізацій, див. :mod:`bubble_sort.style`):

* 🟡 бурштиновий — пара, що порівнюється зараз (у фокусі);
* 🔴 червоний — пара, яку щойно обміняли місцями;
* 🟢 зелений — елемент уже на фінальному місці (відсортований «хвіст»);
* ⬜ сіро-синій — ще не впорядкований елемент.
"""

from __future__ import annotations

from typing import Callable, List, Optional, Sequence, Tuple

import matplotlib.pyplot as plt
import numpy as np

from .core import Event
from .i18n import t
from .style import (
    AMBER_EDGE,
    AMBER_FILL,
    BAR_ACTIVE,
    BAR_EDGE,
    BAR_LABEL,
    BAR_SORTED,
    BAR_SWAP,
    BAR_UNSORTED,
    CURVE_LINEAR,
    CURVE_LINEARITHMIC,
    CURVE_QUADRATIC,
    FIGURE_DPI,
    GREEN_TXT,
    HEADER_TXT,
    MUTED_TXT,
    SUBLABEL_TXT,
    SWAP_COLOR,
    TEXT_DARK,
    TEXT_FORMULA,
    configure_style,
)

# :func:`configure_style` лишається доступною з цього модуля задля зручності
# (приклади імпортують її саме звідси), але визначена в :mod:`bubble_sort.style`.

__all__ = [
    "configure_style",
    "format_value",
    "draw_array_state",
    "draw_array",
    "draw_bubble_step",
    "draw_evolution",
    "draw_result",
    "draw_bubble_idea",
    "draw_growth",
    "step_title",
    "step_caption",
    "step_summary",
    "show_step",
    "print_result",
]

Key = Callable[[object], float]
Label = Callable[[object], str]


# ---------------------------------------------------------------------------
# Допоміжні форматувальники
# ---------------------------------------------------------------------------
def format_value(v: object) -> str:
    """Форматує значення без зайвих нулів (``7`` замість ``7.0``)."""
    if isinstance(v, float) and v.is_integer():
        return f"{int(v)}"
    if isinstance(v, (int, float)):
        return f"{v:g}"
    return str(v)


def _key(key: Optional[Key]) -> Key:
    return key if key is not None else (lambda x: x)


def _label(label: Optional[Label], key: Key) -> Label:
    return label if label is not None else (lambda x: format_value(key(x)))


def array_str(array: Sequence, label: Optional[Label] = None,
              key: Optional[Key] = None) -> str:
    """Масив одним рядком: ``[5, 1, 4, 2, 8, 3]`` (через підписи елементів)."""
    keyf = _key(key)
    lab = _label(label, keyf)
    return "[" + ", ".join(lab(x) for x in array) + "]"


# ---------------------------------------------------------------------------
# Базова панель: масив стовпчиків (малює на переданій осі)
# ---------------------------------------------------------------------------
def draw_array_state(
    ax,
    array: Sequence,
    *,
    key: Optional[Key] = None,
    label: Optional[Label] = None,
    active: Sequence[int] = (),
    swap: bool = False,
    sorted_from: Optional[int] = None,
    max_value: Optional[float] = None,
    show_index: bool = True,
    value_fs: float = 11.0,
    index_fs: float = 9.0,
) -> None:
    """Малює масив стовпчиків у стані одного кроку на осі ``ax``.

    :param key: функція висоти стовпчика (типово — сам елемент).
    :param label: функція підпису стовпчика (типово — значення без нулів).
    :param active: індекси пари, що порівнюється зараз (бурштинові, або червоні
        при ``swap``).
    :param swap: чи саме обмінюють активну пару (тоді вона червона + стрілка ↔).
    :param sorted_from: індекс, з якого «хвіст» уже на своїх місцях (зелений);
        ``None`` — нічого не зафіксовано.
    :param max_value: спільна верхня межа висоти для всіх кадрів (щоб стовпчики
        не «стрибали» між кадрами анімації); типово — максимум цього масиву.
    """
    keyf = _key(key)
    lab = _label(label, keyf)
    heights = [float(keyf(x)) for x in array]
    n = len(array)
    active = set(active)
    top = float(max_value) if max_value is not None else (max(heights) if heights else 1.0)
    top = top * 1.32 or 1.0

    colors = []
    for idx in range(n):
        if sorted_from is not None and idx >= sorted_from:
            colors.append(BAR_SORTED)
        elif idx in active:
            colors.append(BAR_SWAP if swap else BAR_ACTIVE)
        else:
            colors.append(BAR_UNSORTED)

    xs = list(range(n))
    ax.bar(xs, heights, width=0.74, color=colors, edgecolor=BAR_EDGE,
           linewidth=1.2, zorder=2)

    # підписи значень: усередині стовпчика (білим) для високих, над ним — для низьких
    inside_cut = 0.16 * top
    for idx, h in enumerate(heights):
        text = lab(array[idx])
        if h >= inside_cut:
            ax.text(idx, h - 0.012 * top, text, ha="center", va="top",
                    fontsize=value_fs, color=BAR_LABEL, fontweight="bold", zorder=3)
        else:
            ax.text(idx, h + 0.012 * top, text, ha="center", va="bottom",
                    fontsize=value_fs, color=TEXT_DARK, fontweight="bold", zorder=3)

    # стрілка обміну ↔ над активною парою
    if swap and len(active) == 2:
        a, b = sorted(active)
        ya = max(heights[a], heights[b]) + 0.12 * top
        ax.annotate("", xy=(b, ya), xytext=(a, ya),
                    arrowprops=dict(arrowstyle="<->", color=SWAP_COLOR, lw=2.4),
                    zorder=4)
        ax.text((a + b) / 2, ya + 0.015 * top, "⇄", ha="center", va="bottom",
                fontsize=14, color=SWAP_COLOR, fontweight="bold", zorder=4)

    ax.set_xlim(-0.7, n - 0.3)
    ax.set_ylim(0, top)
    if show_index:
        ax.set_xticks(xs)
        ax.set_xticklabels([str(i) for i in xs], fontsize=index_fs, color=MUTED_TXT)
        ax.set_xlabel(t("індекс"), fontsize=index_fs + 0.5, color=HEADER_TXT)
    else:
        ax.set_xticks([])
    ax.set_yticks([])
    for spine in ("top", "right", "left"):
        ax.spines[spine].set_visible(False)
    ax.spines["bottom"].set_color(MUTED_TXT)


def draw_array(
    array: Sequence,
    *,
    key: Optional[Key] = None,
    label: Optional[Label] = None,
    title: Optional[str] = None,
    figsize: Tuple[float, float] = (7, 4.2),
):
    """Малює нейтральний масив стовпчиків (без стану алгоритму).

    :returns: об'єкт ``Figure``.
    """
    fig, ax = plt.subplots(figsize=figsize)
    draw_array_state(ax, array, key=key, label=label)
    ax.set_title(t("Масив (стовпчики — значення елементів)") if title is None else title,
                 fontsize=13)
    fig.tight_layout()
    return fig


# ---------------------------------------------------------------------------
# Текстові заголовки/підписи кроку
# ---------------------------------------------------------------------------
def step_title(event: Event) -> str:
    """Типовий заголовок кадру для події журналу."""
    kind = event["kind"]
    if kind == "init":
        return t("Старт: масив не впорядкований")
    if kind == "compare":
        j = int(event["j"])
        return t("Прохід {i}: порівнюємо a[{j}] і a[{j1}]").format(
            i=event["i"], j=j, j1=j + 1)
    if kind == "pass_end":
        return t("Прохід {i}").format(i=event["i"])
    if kind == "early_stop":
        return t("Прохід {i}").format(i=event["i"])
    return t("Готово: масив відсортовано")


def step_caption(event: Event) -> str:
    """Підпис-вердикт під кадром (що сталося на цьому кроці)."""
    kind = event["kind"]
    if kind == "compare":
        l, r = format_value(event["left"]), format_value(event["right"])
        if event["swapped"]:
            return t("{l} > {r} → обмін").format(l=l, r=r)
        return t("{l} ≤ {r} → лишаємо").format(l=l, r=r)
    if kind == "pass_end":
        locked = int(event["locked"])
        val = format_value(event["array"][locked])
        return t("Прохід {i} завершено: {v} «спливло» на місце {p}").format(
            i=event["i"], v=val, p=locked)
    if kind == "early_stop":
        return t("за прохід жодного обміну → масив відсортовано")
    return ""


def _counters(event: Event) -> str:
    return t("порівнянь: {c}   ·   обмінів: {s}").format(
        c=event["comparisons"], s=event["swaps"])


def _state_args(event: Event) -> dict:
    """Аргументи стану (active/swap/sorted_from) із події журналу."""
    kind = event["kind"]
    if kind == "compare":
        j = int(event["j"])
        return dict(active=(j, j + 1), swap=bool(event["swapped"]),
                    sorted_from=event["sorted_from"])
    return dict(active=(), swap=False, sorted_from=event["sorted_from"])


# ---------------------------------------------------------------------------
# Головний кадр кроку: стовпчики + лічильники + вердикт
# ---------------------------------------------------------------------------
def draw_bubble_step(
    event: Event,
    *,
    key: Optional[Key] = None,
    label: Optional[Label] = None,
    max_value: Optional[float] = None,
    title: Optional[str] = None,
    figsize: Tuple[float, float] = (7.2, 4.6),
):
    """Головний кадр одного кроку: масив стовпчиків, лічильники й вердикт.

    :param event: подія журналу :func:`bubble_sort.core.bubble_sort_steps`.
    :returns: об'єкт ``Figure``.
    """
    fig, ax = plt.subplots(figsize=figsize)
    draw_array_state(ax, event["array"], key=key, label=label,
                     max_value=max_value, **_state_args(event))
    ax.set_title(step_title(event) if title is None else title, fontsize=13)

    caption = step_caption(event)
    color = SWAP_COLOR if (event["kind"] == "compare" and event["swapped"]) else (
        GREEN_TXT if event["kind"] in ("pass_end", "early_stop", "final") else TEXT_FORMULA)
    if caption:
        ax.text(0.5, -0.20, caption, transform=ax.transAxes, ha="center", va="top",
                fontsize=11, color=color, fontweight="bold")
    ax.text(0.5, -0.30, _counters(event), transform=ax.transAxes, ha="center",
            va="top", fontsize=10, color=TEXT_FORMULA)
    fig.tight_layout(rect=(0, 0.06, 1, 1))
    return fig


# ---------------------------------------------------------------------------
# Зведена сітка станів після кожного проходу
# ---------------------------------------------------------------------------
def _pass_frames(events: List[Event]) -> List[Event]:
    """Кадри для зведення: старт + кінець кожного проходу (+ рання зупинка)."""
    return [e for e in events if e["kind"] in ("init", "pass_end", "early_stop")]


def draw_evolution(
    events: List[Event],
    suptitle: str,
    *,
    key: Optional[Key] = None,
    label: Optional[Label] = None,
    ncols: int = 3,
):
    """Зведена сітка: стан масиву на старті й після кожного проходу.

    :param events: повний журнал :func:`bubble_sort.core.bubble_sort_steps`.
    :returns: об'єкт ``Figure``.
    """
    keyf = _key(key)
    frames = _pass_frames(events)
    max_value = max((float(keyf(x)) for e in events for x in e["array"]), default=1.0)

    count = len(frames)
    nrows = (count + ncols - 1) // ncols
    fig, axes = plt.subplots(nrows, ncols, figsize=(ncols * 3.5, nrows * 3.1))
    axes = axes.flatten() if hasattr(axes, "flatten") else [axes]

    for idx, event in enumerate(frames):
        ax = axes[idx]
        draw_array_state(ax, event["array"], key=key, label=label,
                         max_value=max_value, show_index=False, value_fs=9.5,
                         **_state_args(event))
        if event["kind"] == "init":
            title = t("Старт")
            caption = ""
        elif event["kind"] == "early_stop":
            title = t("Прохід {i}").format(i=event["i"])
            caption = t("відсортовано (рання зупинка)")
        else:
            title = t("Прохід {i}").format(i=event["i"])
            caption = t("обмінів за прохід: {s}").format(
                s=_swaps_in_pass(events, int(event["i"])))
        ax.set_title(title, fontsize=11)
        if caption:
            ax.text(0.5, -0.04, caption, transform=ax.transAxes, ha="center",
                    va="top", fontsize=8.5, color=SUBLABEL_TXT)

    for extra in range(count, len(axes)):
        axes[extra].axis("off")

    last = events[-1]
    fig.suptitle(suptitle, fontsize=14)
    fig.text(0.5, 0.005, t("разом: {c} порівнянь, {s} обмінів").format(
        c=last["comparisons"], s=last["swaps"]),
        ha="center", va="bottom", fontsize=10, color=TEXT_FORMULA)
    fig.tight_layout(rect=(0, 0.03, 1, 0.96), h_pad=2.6)
    return fig


def _swaps_in_pass(events: List[Event], i: int) -> int:
    """Скільки обмінів сталося протягом проходу ``i``."""
    return sum(1 for e in events
               if e["kind"] == "compare" and e["i"] == i and e["swapped"])


# ---------------------------------------------------------------------------
# Підсумок: відсортований масив + статистика
# ---------------------------------------------------------------------------
def draw_result(
    events: List[Event],
    *,
    key: Optional[Key] = None,
    label: Optional[Label] = None,
    title: Optional[str] = None,
    figsize: Tuple[float, float] = (7, 4.4),
):
    """Підсумок: відсортований масив (увесь зелений) + лічильники.

    :returns: об'єкт ``Figure``.
    """
    last = events[-1]
    passes = sum(1 for e in events if e["kind"] == "pass_end")
    fig, ax = plt.subplots(figsize=figsize)
    draw_array_state(ax, last["array"], key=key, label=label, sorted_from=0)
    ax.set_title(t("Відсортований масив") if title is None else title, fontsize=13)
    ax.text(0.5, -0.22, t("Результат: {c} порівнянь, {s} обмінів, {p} проходів").format(
        c=last["comparisons"], s=last["swaps"], p=passes),
        transform=ax.transAxes, ha="center", va="top", fontsize=11,
        color=GREEN_TXT, fontweight="bold")
    fig.tight_layout(rect=(0, 0.05, 1, 1))
    return fig


# ---------------------------------------------------------------------------
# Інтуїція: один прохід, найбільший елемент «спливає» в кінець
# ---------------------------------------------------------------------------
def draw_bubble_idea(
    array: Sequence,
    *,
    key: Optional[Key] = None,
    label: Optional[Label] = None,
    figsize: Tuple[float, float] = (8.5, 4.6),
):
    """Ілюстрація для розділу «Інтуїція»: один повний прохід.

    Показує початковий і кінцевий стан масиву після першого проходу: найбільший
    елемент «спливає» в кінець (підсвічений зеленим), а стрілка нагадує, що пари
    порівнюються зліва направо.

    :returns: об'єкт ``Figure``.
    """
    from .core import bubble_sort_steps

    keyf = _key(key)
    a = list(array)
    n = len(a)
    # один прохід наївної бульбашки (i = 0)
    _, events = bubble_sort_steps(a, key=key)
    after_pass0 = next(e for e in events if e["kind"] == "pass_end" and e["i"] == 0)
    max_value = max(float(keyf(x)) for x in a)

    fig, (ax0, ax1) = plt.subplots(1, 2, figsize=figsize)
    draw_array_state(ax0, a, key=key, label=label, max_value=max_value,
                     show_index=False)
    ax0.set_title(t("Старт"), fontsize=12)
    draw_array_state(ax1, after_pass0["array"], key=key, label=label,
                     max_value=max_value, show_index=False,
                     sorted_from=after_pass0["sorted_from"])
    ax1.set_title(t("Прохід {i}").format(i=0), fontsize=12)

    fig.suptitle(t("Один прохід: найбільший елемент «спливає» в кінець"), fontsize=13.5)
    fig.text(0.5, 0.02,
             t("сусідні пари порівнюються зліва направо; більший «штовхається» праворуч"),
             ha="center", va="bottom", fontsize=10, color=SUBLABEL_TXT)
    fig.tight_layout(rect=(0, 0.05, 1, 0.93))
    return fig


# ---------------------------------------------------------------------------
# Графік складності: n² проти n·log n
# ---------------------------------------------------------------------------
def draw_growth(
    n_max: int = 32,
    *,
    figsize: Tuple[float, float] = (7.6, 5.0),
):
    """Графік зростання кількості порівнянь: :math:`n^2` проти :math:`n\\log n`.

    Червона крива — гірший випадок бульбашки (:math:`\\approx n^2/2`), синя —
    ефективні сортування (:math:`\\approx n\\log_2 n`), зелена — найкращий
    випадок бульбашки з ранньою зупинкою (:math:`\\approx n`). На цьому
    масштабі вже видно, чому :math:`O(n^2)` непрактичне для великих ``n``.

    :returns: об'єкт ``Figure``.
    """
    n = np.arange(1, n_max + 1, dtype=float)
    quad = n * (n - 1) / 2.0
    nlogn = n * np.log2(np.maximum(n, 1.0))
    lin = n - 1

    fig, ax = plt.subplots(figsize=figsize)
    ax.plot(n, quad, color=CURVE_QUADRATIC, linewidth=2.6,
            label=t("бульбашка — гірший випадок ≈ n²/2"))
    ax.plot(n, nlogn, color=CURVE_LINEARITHMIC, linewidth=2.6,
            label=t("ефективні сортування ≈ n·log n"))
    ax.plot(n, lin, color=CURVE_LINEAR, linewidth=2.2, linestyle="--",
            label=t("бульбашка — найкращий випадок ≈ n"))

    ax.set_title(t("Скільки порівнянь? n² проти n·log n"), fontsize=13)
    ax.set_xlabel(t("розмір масиву n"), fontsize=11, color=HEADER_TXT)
    ax.set_ylabel(t("кількість порівнянь (приблизно)"), fontsize=11, color=HEADER_TXT)
    ax.legend(loc="upper left", fontsize=9.5, frameon=True, framealpha=0.92)
    ax.grid(True, linestyle=":", alpha=0.45)
    ax.margins(x=0.01)
    ax.set_ylim(bottom=0)
    fig.tight_layout()
    return fig


# ---------------------------------------------------------------------------
# Текстовий підсумок кроку + кадр
# ---------------------------------------------------------------------------
def step_summary(event: Event, *, label: Optional[Label] = None,
                 key: Optional[Key] = None) -> str:
    """Повертає текстовий підсумок однієї події журналу (що сталося і чому)."""
    arr = array_str(event["array"], label=label, key=key)
    kind = event["kind"]
    if kind == "init":
        return f"{t('Старт: масив не впорядкований')}: {arr}"
    if kind == "compare":
        return f"{step_title(event)}: {step_caption(event)}   {arr}"
    if kind in ("pass_end", "early_stop"):
        return f"{step_caption(event)}   {arr}"
    return f"{t('Готово: масив відсортовано')}: {arr}"


def show_step(
    event: Event,
    *,
    key: Optional[Key] = None,
    label: Optional[Label] = None,
    max_value: Optional[float] = None,
    save_path: Optional[str] = None,
):
    """Друкує текстовий підсумок події та малює головний кадр кроку.

    :param save_path: якщо задано — зберігає кадр у файл.
    :returns: об'єкт ``Figure``.
    """
    print(step_summary(event, label=label, key=key))
    fig = draw_bubble_step(event, key=key, label=label, max_value=max_value)
    if save_path:
        fig.savefig(save_path, bbox_inches="tight", dpi=FIGURE_DPI)
    return fig


def print_result(events: List[Event], *, key: Optional[Key] = None,
                 label: Optional[Label] = None) -> None:
    """Друкує підсумок: вхід, вихід і лічильники (формат для консолі/README)."""
    first, last = events[0], events[-1]
    passes = sum(1 for e in events if e["kind"] == "pass_end")
    print(t("Вхід:  {arr}").format(arr=array_str(first["array"], label=label, key=key)))
    print(t("Вихід: {arr}").format(arr=array_str(last["array"], label=label, key=key)))
    print(t("Порівнянь: {c}   Обмінів: {s}   Проходів: {p}").format(
        c=last["comparisons"], s=last["swaps"], p=passes))

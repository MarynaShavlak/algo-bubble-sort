# -*- coding: utf-8 -*-
"""Двомовні підписи для візуалізацій (uk за замовчуванням / en).

Замість важкої інфраструктури ``gettext``/``.po`` тут застосовано прийом
**«вихідний рядок — це і є ключ»**: ключем у словнику перекладів виступає сам
український рядок. Наслідки:

* **Мова за замовчуванням лишається байт-у-байт незмінною.** Коли ``LANG == "uk"``,
  :func:`t` повертає аргумент *без жодного пошуку* — український вивід (і всі
  раніше згенеровані рисунки) ідентичні тим, що були б і без i18n узагалі.
* **Відсутній переклад «деградує» безпечно** до вихідного рядка (``_EN.get(s, s)``):
  забули перекласти — отримаєте український підпис, а не ``KeyError`` чи ``"???"``.
* **Нуль інфраструктури** — один Python-файл, жодних білд-кроків.

Оркестратор (скрипти ``examples/``) перемикає мову через :func:`set_lang`
(``"en"`` із аргументів CLI) і кладе рисунки в ``docs/images/en/``. Той самий код
малювання, той самий білдер — змінюється лише глобальний ``LANG``, і всі виклики
:func:`t` всередині повертають переклад. Жодна функція-фігура не знає про мову.

Правила вживання у коді фігур:

* обгортайте **шаблон**, а не результат: ``t("…{x}…").format(x=v)``, ніколи
  ``t(f"…{v}…")`` — інакше ключ щоразу інакший і переклад не знайдеться;
* ключ у :data:`_EN` має збігатися з рядком у коді **символ-у-символ**, включно з
  пробілами, переносами ``\\n``, тире (``–`` en-dash ≠ ``-`` дефіс), стрілками
  (``→``, ``↔``) та позначками ``✓``/``✗``;
* суто символьні/числові рядки (без жодного українського слова — напр. ``"5 > 3"``)
  у словник НЕ заносимо: :func:`t` поверне їх незмінними, а виглядають вони
  однаково обома мовами.
"""

from __future__ import annotations

import re
from typing import Dict, Set

#: Мова за замовчуванням (= вихідна мова рядків-ключів у коді).
LANG = "uk"

#: Будь-яка кирилична літера — ознака «це український рядок, а не формула/символи».
_CYRILLIC = re.compile(r"[Ѐ-ӿ]")

#: Аудит повноти перекладу: рядки з кирилицею, які в режимі ``en`` НЕ знайшлися в
#: :data:`_EN` (тобто лишилися б українськими). Наповнюється на льоту в :func:`t`;
#: має бути порожнім після повного прогону ``en`` — це й перевіряють тести/збірка.
missing_translations: Set[str] = set()


def set_lang(lang: str) -> None:
    """Встановити мову підписів: ``"uk"`` (типово) або ``"en"``."""
    global LANG
    assert lang in ("uk", "en"), lang
    LANG = lang


def get_lang() -> str:
    """Повернути поточну мову підписів (``"uk"`` або ``"en"``)."""
    return LANG


def t(s: str) -> str:
    """Повернути підпис мовою :data:`LANG` (ключ — вихідний український рядок).

    Для ``LANG == "uk"`` повертає ``s`` без змін (нульовий ризик регресій); для
    ``"en"`` — переклад із :data:`_EN`, а якщо його немає — безпечно сам ``s``.
    Якщо в режимі ``en`` рядок містить кирилицю, але перекладу немає, він
    запам'ятовується в :data:`missing_translations` (мовчазний аудит — не падаємо,
    лише фіксуємо «забутий» ключ).
    """
    if LANG == "uk":
        return s                # мова за замовчуванням: жодного пошуку, байт-у-байт
    out = _EN.get(s)
    if out is None:
        if _CYRILLIC.search(s):
            missing_translations.add(s)   # забутий/неточний ключ — фіксуємо для аудиту
        return s                # відсутній ключ -> безпечно повертаємо вихідний рядок
    return out


# ---------------------------------------------------------------------------
# Словник перекладів (uk -> en).
#
# Згруповано за місцем появи. Шаблони з {плейсхолдерами} перекладені цілком — у
# коді їх викликають як t(шаблон).format(...). НЕ перейменовуйте плейсхолдери:
# їхні імена мусять збігатися з тими, що у виклику .format().
# ---------------------------------------------------------------------------
_EN: Dict[str, str] = {
    # --- visualization: заголовки та підписи масиву ---------------------------
    "Масив (стовпчики — значення елементів)": "Array (bars are the element values)",
    "індекс": "index",
    "порівнянь: {c}   ·   обмінів: {s}": "comparisons: {c}   ·   swaps: {s}",
    "Прохід {i}: порівнюємо a[{j}] і a[{j1}]":
        "Pass {i}: comparing a[{j}] and a[{j1}]",
    "{l} > {r} → обмін": "{l} > {r} → swap",
    "{l} ≤ {r} → лишаємо": "{l} ≤ {r} → keep",
    "Старт: масив не впорядкований": "Start: the array is unsorted",
    "Готово: масив відсортовано": "Done: the array is sorted",
    "Прохід {i} завершено: {v} «спливло» на місце {p}":
        "Pass {i} done: {v} bubbled up to position {p}",
    "за прохід жодного обміну → масив відсортовано":
        "no swaps in the whole pass → the array is sorted",

    # --- visualization.draw_evolution -----------------------------------------
    "Еволюція: масив після кожного проходу": "Evolution: the array after each pass",
    "Старт": "Start",
    "Прохід {i}": "Pass {i}",
    "обмінів за прохід: {s}": "swaps in the pass: {s}",
    "відсортовано (рання зупинка)": "sorted (early exit)",
    "разом: {c} порівнянь, {s} обмінів": "total: {c} comparisons, {s} swaps",

    # --- visualization.draw_result --------------------------------------------
    "Відсортований масив": "The sorted array",
    "Результат: {c} порівнянь, {s} обмінів, {p} проходів":
        "Result: {c} comparisons, {s} swaps, {p} passes",

    # --- visualization.draw_bubble_idea (інтуїція: один прохід) ---------------
    "Один прохід: найбільший елемент «спливає» в кінець":
        "One pass: the largest element bubbles to the end",
    "сусідні пари порівнюються зліва направо; більший «штовхається» праворуч":
        "adjacent pairs are compared left to right; the larger is pushed right",

    # --- visualization.draw_growth (графік складності) ------------------------
    "Скільки порівнянь? n² проти n·log n": "How many comparisons? n² vs. n·log n",
    "розмір масиву n": "array size n",
    "кількість порівнянь (приблизно)": "number of comparisons (approx.)",
    "бульбашка — гірший випадок ≈ n²/2": "bubble — worst case ≈ n²/2",
    "ефективні сортування ≈ n·log n": "efficient sorts ≈ n·log n",
    "бульбашка — найкращий випадок ≈ n": "bubble — best case ≈ n",

    # --- walkthrough: легенда підсвічування коду -------------------------------
    "активний рядок": "active line",
    "обмін (a[j] > a[j+1])": "swap (a[j] > a[j+1])",
    "відсортовано": "sorted",

    # --- walkthrough: заголовки/підписи знімків --------------------------------
    "Старт: масив як на вході": "Start: the array as given",
    "Прохід {i}, j={j}: порівнюємо a[{j}] і a[{j1}]":
        "Pass {i}, j={j}: comparing a[{j}] and a[{j1}]",
    "a[{j}] > a[{j1}]?  ({l} > {r})": "a[{j}] > a[{j1}]?  ({l} > {r})",
    "{l} > {r} — істина → міняємо місцями ✔": "{l} > {r} — true → swap them ✔",
    "{l} ≤ {r} — хибність → лишаємо як є": "{l} ≤ {r} — false → leave as is",
    "Прохід {i} завершено": "Pass {i} done",
    "{v} стало на фінальне місце (індекс {p})": "{v} reached its final spot (index {p})",
    "рання зупинка: за прохід не було обмінів": "early exit: no swaps in the pass",
    "Готово": "Done",
    "масив відсортовано за {c} порівнянь і {s} обмінів":
        "the array is sorted in {c} comparisons and {s} swaps",

    # --- _common.report_result (підсумок у консоль) ----------------------------
    "Вхід:  {arr}": "Input:  {arr}",
    "Вихід: {arr}": "Output: {arr}",
    "Порівнянь: {c}   Обмінів: {s}   Проходів: {p}":
        "Comparisons: {c}   Swaps: {s}   Passes: {p}",
    "\nРисунки збережено у: {path}": "\nFigures saved to: {path}",

    # --- examples/00_intuition -------------------------------------------------
    "Збережено рисунки інтуїції: масив і один прохід («спливання»).":
        "Saved the intuition figures: the array and one pass (the “bubbling”).",

    # --- examples/01_intro -----------------------------------------------------
    "Покроковий розбір масиву {arr}": "Step-by-step walkthrough of the array {arr}",
    "Прохід i = {i}": "Pass i = {i}",
    "  → масив після проходу: {arr};  обмінів: {s};  «спливло»: {v} (індекс {p})":
        "  → array after the pass: {arr};  swaps: {s};  bubbled up: {v} (index {p})",
    "Журнал: {n} подій ({k} порівнянь, {sw} обмінів, {p} проходів).":
        "Journal: {n} events ({k} comparisons, {sw} swaps, {p} passes).",
    "Звірка: наївна та оптимізована версії дають той самий результат, що й sorted() ✓":
        "Cross-check: the naive and optimized versions match Python's built-in sorted() ✓",

    # --- examples/02_optimized -------------------------------------------------
    "Найкращий випадок — вже відсортований масив {arr}":
        "Best case — the already sorted array {arr}",
    "Гірший випадок — зворотно відсортований масив {arr}":
        "Worst case — the reverse sorted array {arr}",
    "  наївна: {c} порівнянь, {s} обмінів": "  naive: {c} comparisons, {s} swaps",
    "  оптимізована: {c} порівнянь, {s} обмінів, {p} прохід(и)":
        "  optimized: {c} comparisons, {s} swaps, {p} pass(es)",
    "Рання зупинка економить {d} порівнянь на вже відсортованому вході.":
        "Early exit saves {d} comparisons on already sorted input.",
    "На зворотному вході оптимізація не допомагає: {c} порівнянь у будь-якому разі.":
        "On reverse input the optimization does not help: {c} comparisons either way.",

    # --- examples/03_stability -------------------------------------------------
    "Стабільність на масиві з дублікатами": "Stability on an array with duplicates",
    "Вхід (підписи показують початковий порядок рівних ключів):":
        "Input (labels show the original order of equal keys):",
    "Вихід (рівні ключі зберегли початковий порядок):":
        "Output (equal keys kept their original order):",
    "Стабільно ✓: серед рівних ключів порядок підписів не змінився.":
        "Stable ✓: among equal keys the order of labels is unchanged.",

    # --- examples/04_animations ------------------------------------------------
    "Генерую GIF/MP4-анімації…": "Generating GIF/MP4 animations…",
    "  {name}: {n} кадрів": "  {name}: {n} frames",

    # --- examples/05_code_walkthrough ------------------------------------------
    "Генерую покрокові панелі «код ↔ масив»…":
        "Generating step-by-step code ↔ array panels…",
    "Код ↔ масив: один рядок на кожне порівняння":
        "Code ↔ array: one row per comparison",
    "  {name}: сітка, {n} рядків": "  {name}: grid, {n} rows",
    "  {name}: анімація, {n} кадрів": "  {name}: animation, {n} frames",

    # --- animation.save_animation (діагностика MP4, рідкісні шляхи) ------------
    "  ({name} пропущено — ffmpeg недоступний; pip install imageio-ffmpeg для відео)":
        "  ({name} skipped — ffmpeg unavailable; pip install imageio-ffmpeg for video)",
    "  ({name} пропущено: {err})": "  ({name} skipped: {err})",
}

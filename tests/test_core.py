"""Тести коректності бульбашкового сортування.

Покривають те, про що йдеться в README:

* наївна та оптимізована версії дають **той самий результат, що й вбудований
  ``sorted()``** — на всіх навчальних інстансах і на серії випадкових масивів;
* **стабільність**: порядок рівних ключів зберігається;
* крайові випадки: порожній масив, один елемент, усі однакові, вже
  відсортований, зворотно відсортований;
* інструментована версія (:func:`bubble_sort_steps`) повторює базову дія в дію,
  а її журнал подій внутрішньо узгоджений (лічильники ростуть монотонно, обміни
  лише на справжніх перестановках, наприкінці масив відсортовано);
* **лічильники** (:func:`count_operations`): найкращий випадок :math:`O(n)`,
  гірший :math:`O(n^2)`.

Запуск::

    pytest                       # якщо встановлено pytest
    python tests/test_core.py    # без pytest (вбудований раннер)
"""

from __future__ import annotations

import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from bubble_sort import (  # noqa: E402
    bubble_sort,
    bubble_sort_optimized,
    bubble_sort_steps,
    count_operations,
    is_sorted,
)

# --- навчальні інстанси (ті самі, що в examples/_arrays.py) ------------------
INTRO = [5, 1, 4, 2, 8, 3]
SORTED = [1, 2, 3, 4, 5, 6]
REVERSED = [6, 5, 4, 3, 2, 1]
ALL_EQUAL = [7, 7, 7, 7]
WITH_NEG = [3, -2, 0, -5, 8, -2, 1]
INSTANCES = [INTRO, SORTED, REVERSED, ALL_EQUAL, WITH_NEG, [], [42], [2, 1]]


def _tagged(values):
    """``[3, 1, 3]`` → ``[(3, 1), (1, 1), (3, 2)]`` (значення + № копії)."""
    seen, items = {}, []
    for v in values:
        seen[v] = seen.get(v, 0) + 1
        items.append((v, seen[v]))
    return items


def test_naive_matches_sorted():
    """Наївна версія = вбудований sorted() на всіх інстансах."""
    for arr in INSTANCES:
        assert bubble_sort(list(arr)) == sorted(arr), arr


def test_optimized_matches_sorted():
    """Оптимізована версія = вбудований sorted() на всіх інстансах."""
    for arr in INSTANCES:
        assert bubble_sort_optimized(list(arr)) == sorted(arr), arr


def test_steps_result_matches_sorted():
    """Інструментована версія (наївна й оптимізована) = sorted()."""
    for arr in INSTANCES:
        naive, _ = bubble_sort_steps(arr)
        opt, _ = bubble_sort_steps(arr, optimized=True)
        assert naive == sorted(arr) == opt, arr


def test_all_three_versions_agree():
    """Базова, оптимізована та інструментована дають однаковий результат."""
    for arr in INSTANCES:
        base = bubble_sort(list(arr))
        opt = bubble_sort_optimized(list(arr))
        steps, _ = bubble_sort_steps(arr)
        assert base == opt == steps == sorted(arr), arr


def test_random_arrays_match_sorted():
    """Серія випадкових масивів: усі версії збігаються зі sorted()."""
    rng = random.Random(20260617)
    for _ in range(200):
        n = rng.randint(0, 25)
        arr = [rng.randint(-50, 50) for _ in range(n)]
        expected = sorted(arr)
        assert bubble_sort(list(arr)) == expected
        assert bubble_sort_optimized(list(arr)) == expected
        naive, _ = bubble_sort_steps(arr)
        opt, _ = bubble_sort_steps(arr, optimized=True)
        assert naive == expected == opt


def test_input_not_mutated_by_steps():
    """bubble_sort_steps працює над копією — вхідний список не змінюється."""
    arr = list(INTRO)
    bubble_sort_steps(arr)
    assert arr == INTRO


def test_base_sorts_in_place_and_returns_same_list():
    """Базова версія сортує НА МІСЦІ й повертає той самий об'єкт-список."""
    arr = list(INTRO)
    result = bubble_sort(arr)
    assert result is arr            # той самий об'єкт
    assert arr == sorted(INTRO)     # відсортований на місці


def test_stability_equal_keys_keep_order():
    """Стабільність: серед рівних ключів зберігається початковий порядок."""
    items = _tagged([3, 1, 3, 2, 1, 3, 2, 1])
    key = lambda it: it[0]  # noqa: E731
    result, _ = bubble_sort_steps(items, key=key)
    # вбудований sorted стабільний — звіряємося з ним
    assert result == sorted(items, key=key)
    # і прямо: серед рівних ключів номери копій ідуть зростанням
    last = {}
    for value, copy_no in result:
        assert copy_no > last.get(value, -1), (value, copy_no)
        last[value] = copy_no


def test_count_operations_best_case():
    """Найкращий випадок: вже відсортований масив + оптимізація = O(n)."""
    stats = count_operations(SORTED, optimized=True)
    n = len(SORTED)
    assert stats == {"comparisons": n - 1, "swaps": 0, "passes": 1}


def test_count_operations_worst_case():
    """Гірший випадок: зворотний масив = n(n-1)/2 порівнянь і стільки ж обмінів."""
    n = len(REVERSED)
    expected = n * (n - 1) // 2
    for optimized in (False, True):
        stats = count_operations(REVERSED, optimized=optimized)
        assert stats["comparisons"] == expected
        assert stats["swaps"] == expected
        assert stats["passes"] == n - 1


def test_count_operations_naive_always_full():
    """Наївна версія завжди робить n-1 проходів і n(n-1)/2 порівнянь."""
    n = len(INTRO)
    stats = count_operations(INTRO, optimized=False)
    assert stats["comparisons"] == n * (n - 1) // 2
    assert stats["passes"] == n - 1


def test_optimized_never_more_work_than_naive():
    """Оптимізація ніколи не робить БІЛЬШЕ порівнянь за наївну версію."""
    for arr in INSTANCES + [[5, 4, 3, 1, 2, 6, 7, 8]]:
        naive = count_operations(arr, optimized=False)
        opt = count_operations(arr, optimized=True)
        assert opt["comparisons"] <= naive["comparisons"], arr
        assert opt["swaps"] == naive["swaps"], arr   # обміни ті самі, лише проходів менше


def test_events_journal_consistency():
    """Журнал подій внутрішньо узгоджений (на ньому стоять усі візуалізації)."""
    _, events = bubble_sort_steps(INTRO)
    n = len(INTRO)

    assert events[0]["kind"] == "init"
    assert events[0]["array"] == INTRO
    assert events[0]["comparisons"] == 0 and events[0]["swaps"] == 0
    assert events[-1]["kind"] == "final"
    assert events[-1]["array"] == sorted(INTRO)
    assert events[-1]["sorted_from"] == 0

    comparisons = [e for e in events if e["kind"] == "compare"]
    assert len(comparisons) == n * (n - 1) // 2   # наївна: усі порівняння

    prev_c, prev_s = 0, 0
    for e in events:
        assert e["comparisons"] >= prev_c          # лічильники не спадають
        assert e["swaps"] >= prev_s
        prev_c, prev_s = e["comparisons"], e["swaps"]
        if e["kind"] == "compare":
            # обмін стається тоді й лише тоді, коли лівий ключ більший
            assert e["swapped"] == (e["left"] > e["right"])

    # обмінів стільки ж, скільки подій-обмінів
    assert events[-1]["swaps"] == sum(1 for e in comparisons if e["swapped"])


def test_early_stop_emitted_only_when_optimized():
    """Подія early_stop з'являється лише в оптимізованій версії."""
    _, naive = bubble_sort_steps(SORTED, optimized=False)
    _, opt = bubble_sort_steps(SORTED, optimized=True)
    assert not any(e["kind"] == "early_stop" for e in naive)
    assert any(e["kind"] == "early_stop" for e in opt)


def test_edge_cases():
    """Крайові випадки: порожній масив, один елемент, усі однакові."""
    for arr in ([], [42], ALL_EQUAL):
        assert bubble_sort(list(arr)) == sorted(arr)
        assert bubble_sort_optimized(list(arr)) == sorted(arr)
        result, events = bubble_sort_steps(arr)
        assert result == sorted(arr)
        assert events[0]["kind"] == "init" and events[-1]["kind"] == "final"
    # усі однакові: жодного обміну, оптимізація зупиняється після першого проходу
    stats = count_operations(ALL_EQUAL, optimized=True)
    assert stats["swaps"] == 0 and stats["passes"] == 1


def test_is_sorted():
    assert is_sorted([1, 2, 3, 3, 4])
    assert is_sorted([])
    assert is_sorted([5])
    assert not is_sorted([1, 3, 2])
    assert is_sorted(_tagged([1, 1, 2, 3]), key=lambda it: it[0])


def _run_without_pytest():
    """Мінімальний раннер на випадок, якщо pytest не встановлено."""
    tests = [v for k, v in sorted(globals().items()) if k.startswith("test_")]
    failures = 0
    for test in tests:
        try:
            test()
            print(f"PASS  {test.__name__}")
        except AssertionError as exc:
            failures += 1
            print(f"FAIL  {test.__name__}: {exc}")
    print(f"\n{len(tests) - failures}/{len(tests)} тестів пройдено")
    return failures


if __name__ == "__main__":
    sys.exit(1 if _run_without_pytest() else 0)

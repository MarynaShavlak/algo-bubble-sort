"""Реалізації бульбашкового сортування (Bubble Sort).

Модуль містить три рівні реалізації — від базової «з конспекту» до
навчально-інструментованої:

* :func:`bubble_sort` — базова реалізація з конспекту: два вкладені цикли й
  обмін сусідніх елементів, якщо вони стоять у неправильному порядку. Саме її
  код розібрано в README рядок за рядком.
* :func:`bubble_sort_optimized` — оптимізована версія з прапорцем ``swapped``:
  якщо за цілий прохід не сталося жодного обміну, масив уже відсортований —
  виходимо достроково. Це дає найкращий випадок :math:`O(n)` на вже
  впорядкованому вході.
* :func:`bubble_sort_steps` — інструментована версія для покрокового розбору.
  Повторює логіку базової (або оптимізованої) реалізації **дія в дію**, але
  після кожного порівняння кладе у **журнал подій** знімок стану масиву разом
  із лічильниками порівнянь і обмінів. Саме її використовують візуалізації.

Допоміжні утиліти: :func:`count_operations` (порівняння/обміни/проходи без
журналу), :func:`is_sorted` (перевірка впорядкованості за ключем).

Бульбашкове сортування працює над **масивом** (списком) і сортує його **на
місці** (``O(1)`` додаткової пам'яті). Воно **стабільне**: рівні елементи
ніколи не міняються місцями (умова обміну строга — ``>``), тож їхній взаємний
порядок зберігається. Цей модуль НЕ залежить від ``matplotlib`` — ``import
bubble_sort`` лишається легким.
"""

from __future__ import annotations

from typing import Callable, Dict, Hashable, List, Optional, Sequence

#: Один запис журналу подій :func:`bubble_sort_steps` (див. докстрінг функції).
Event = Dict[str, object]


def bubble_sort(lst):
    """Базова реалізація бульбашкового сортування (код з конспекту).

    Код навмисно збережено у вигляді «з конспекту» — саме він розібраний у
    README рядок за рядком. Сортує список ``lst`` **на місці** за зростанням і
    повертає його ж.

    Зовнішній цикл ``for i`` лічить проходи (їх ``n-1``); після кожного проходу
    найбільший із-поміж нерозставлених елементів «спливає» в кінець, тож
    внутрішній цикл щоразу коротший на один (``n-i-1``). Внутрішній цикл
    порівнює сусідні елементи й міняє їх місцями, якщо лівий більший за правий.

    Складність: :math:`O(n^2)` порівнянь у гіршому та середньому випадках,
    :math:`O(1)` додаткової пам'яті.
    """
    n = len(lst)
    for i in range(0, n - 1):
        for j in range(0, n - i - 1):
            if lst[j] > lst[j + 1]:
                lst[j], lst[j + 1] = lst[j + 1], lst[j]
    return lst


def bubble_sort_optimized(lst):
    """Оптимізована бульбашка: прапорець ``swapped`` + рання зупинка.

    Відмінність від :func:`bubble_sort` — одна змінна ``swapped``: якщо за цілий
    прохід внутрішнього циклу не сталося **жодного** обміну, масив уже
    відсортований, і немає сенсу робити решту проходів — виходимо з циклу.

    На вже впорядкованому вході це дає найкращий випадок :math:`O(n)`: один
    прохід без обмінів — і алгоритм завершується. У гіршому випадку (зворотно
    впорядкований вхід) поведінка та сама, що в базовій версії, — :math:`O(n^2)`.
    """
    n = len(lst)
    for i in range(0, n - 1):
        swapped = False
        for j in range(0, n - i - 1):
            if lst[j] > lst[j + 1]:
                lst[j], lst[j + 1] = lst[j + 1], lst[j]
                swapped = True
        if not swapped:
            break
    return lst


def _identity(x):
    """Ключ за замовчуванням: сам елемент."""
    return x


def bubble_sort_steps(
    lst: Sequence,
    *,
    optimized: bool = False,
    key: Optional[Callable[[object], Hashable]] = None,
) -> "tuple[list, List[Event]]":
    """Інструментована бульбашка для покрокового розбору.

    Повторює :func:`bubble_sort` (або :func:`bubble_sort_optimized` при
    ``optimized=True``) **дія в дію** — той самий порядок порівнянь і обмінів,
    — але після кожної значущої події кладе у журнал знімок стану масиву.
    Працює над **копією** ``lst`` (вхід не змінюється).

    :param optimized: рахувати з раннім виходом за прапорцем ``swapped``.
    :param key: функція ключа для порівняння (типово — сам елемент). Дозволяє
        сортувати «мічені» елементи за полем-ключем: умова обміну строга
        (``>``), тож рівні ключі ніколи не міняються місцями — це й робить
        сортування **стабільним**.

    :returns: кортеж ``(result, events)``, де ``result`` — відсортований список,
        а ``events`` — журнал подій. Типи подій (поле ``kind``):

        * ``"init"`` — стартовий знімок (масив як на вході);
        * ``"compare"`` — одне порівняння сусідньої пари ``(j, j+1)``:
          ``before`` (масив до можливого обміну), ``array`` (після),
          ``left``/``right`` (ключі порівнюваних елементів), ``swapped``;
        * ``"pass_end"`` — кінець проходу ``i``: елемент на позиції ``locked``
          став на своє місце (зафіксований «хвіст» виріс);
        * ``"early_stop"`` — прохід без жодного обміну (лише ``optimized``):
          масив уже відсортований, далі не йдемо;
        * ``"final"`` — підсумок (масив відсортовано).

        Спільні поля будь-якої події: ``array`` (знімок масиву), ``i`` (номер
        проходу), ``j`` (індекс у внутрішньому циклі), ``sorted_from`` (індекс,
        починаючи з якого «хвіст» уже на своїх місцях), ``comparisons`` і
        ``swaps`` (накопичені лічильники).
    """
    a = list(lst)
    n = len(a)
    keyf = key if key is not None else _identity
    comparisons = 0
    swaps = 0

    def snapshot(kind: str, *, i: Optional[int], j: Optional[int],
                 sorted_from: int, **extra: object) -> Event:
        ev: Event = {
            "kind": kind,
            "array": list(a),
            "i": i,
            "j": j,
            "sorted_from": sorted_from,
            "comparisons": comparisons,
            "swaps": swaps,
        }
        ev.update(extra)
        return ev

    events: List[Event] = [snapshot("init", i=None, j=None, sorted_from=n)]

    for i in range(0, n - 1):
        swapped_in_pass = False
        # під час проходу i зафіксовано вже i елементів у хвості
        sorted_from = n - i
        for j in range(0, n - i - 1):
            left, right = keyf(a[j]), keyf(a[j + 1])
            before = list(a)
            comparisons += 1
            will_swap = left > right
            if will_swap:
                a[j], a[j + 1] = a[j + 1], a[j]
                swaps += 1
                swapped_in_pass = True
            events.append(snapshot(
                "compare", i=i, j=j, sorted_from=sorted_from,
                before=before, left=left, right=right, swapped=will_swap))

        locked = n - i - 1  # позиція, що остаточно стала на місце цим проходом
        events.append(snapshot(
            "pass_end", i=i, j=None, sorted_from=locked,
            locked=locked, swapped_in_pass=swapped_in_pass))

        if optimized and not swapped_in_pass:
            # за цілий прохід жодного обміну → масив уже відсортований
            events.append(snapshot(
                "early_stop", i=i, j=None, sorted_from=0,
                passes=i + 1))
            break

    events.append(snapshot("final", i=None, j=None, sorted_from=0))
    return a, events


def count_operations(
    lst: Sequence,
    *,
    optimized: bool = False,
    key: Optional[Callable[[object], Hashable]] = None,
) -> Dict[str, int]:
    """Лічильники методу без журналу: порівняння, обміни, кількість проходів.

    Зручно для таблиць «ціни» алгоритму (найкращий / середній / гірший випадок).
    Рахує через :func:`bubble_sort_steps`, тож числа гарантовано збігаються з
    тими, що показано в покрокових кадрах.

    :returns: словник ``{"comparisons": …, "swaps": …, "passes": …}``.
    """
    _, events = bubble_sort_steps(lst, optimized=optimized, key=key)
    last = events[-1]
    passes = sum(1 for e in events if e["kind"] == "pass_end")
    return {
        "comparisons": int(last["comparisons"]),
        "swaps": int(last["swaps"]),
        "passes": passes,
    }


def is_sorted(
    lst: Sequence,
    *,
    key: Optional[Callable[[object], Hashable]] = None,
) -> bool:
    """Чи впорядкований ``lst`` за зростанням (за ключем ``key``)?"""
    keyf = key if key is not None else _identity
    return all(keyf(lst[i]) <= keyf(lst[i + 1]) for i in range(len(lst) - 1))

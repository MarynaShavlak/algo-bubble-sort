"""Навчальна реалізація та візуалізація бульбашкового сортування (Bubble Sort).

Пакет розділено на модулі:

* :mod:`bubble_sort.core` — сам алгоритм (``bubble_sort``,
  ``bubble_sort_optimized``, ``bubble_sort_steps``), лічильники операцій та
  утиліти;
* :mod:`bubble_sort.visualization` — функції малювання масиву стовпчиків, кроків,
  еволюції, підсумку та графіка складності (потребують ``matplotlib``);
* :mod:`bubble_sort.walkthrough` — покрокова візуалізація «код ↔ масив» із
  підсвічуванням активних рядків коду (потребує ``matplotlib``);
* :mod:`bubble_sort.animation` — збірка анімацій GIF (Pillow) + MP4 (ffmpeg).

``core`` та ``i18n`` не тягнуть ``matplotlib``, тож ``import bubble_sort``
лишається легким; модулі малювання імпортують явно
(``from bubble_sort.visualization import …`` / ``… .walkthrough import …``).

Приклад::

    from bubble_sort import bubble_sort, bubble_sort_optimized

    print(bubble_sort([5, 1, 4, 2, 8, 3]))            # [1, 2, 3, 4, 5, 8]
    print(bubble_sort_optimized([1, 2, 3, 4, 5, 6]))  # [1, 2, 3, 4, 5, 6] (один прохід)
"""

from .core import (
    Event,
    bubble_sort,
    bubble_sort_optimized,
    bubble_sort_steps,
    count_operations,
    is_sorted,
)
from .i18n import get_lang, set_lang, t

__all__ = [
    "bubble_sort",
    "bubble_sort_optimized",
    "bubble_sort_steps",
    "count_operations",
    "is_sorted",
    "Event",
    # двомовні підписи (uk/en) — без важких залежностей, тож безпечно тут
    "t",
    "set_lang",
    "get_lang",
]

# Єдине джерело правди для версії пакета: pyproject.toml читає його звідси через
# [tool.setuptools.dynamic] version = { attr = "bubble_sort.__version__" }.
__version__ = "1.0.0"

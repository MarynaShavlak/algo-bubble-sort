# Швидкий старт

**🇺🇦 Українська**  ·  [🇬🇧 English](USAGE.en.md)

> Частина документації проєкту [«Бульбашкове сортування: покроковий розбір»](README.md). Тут — команди встановлення, запуску прикладів і тестів. Структуру репозиторію див. у [PROJECT_STRUCTURE.md](PROJECT_STRUCTURE.md).

> **Потрібен Python ≥ 3.8.** Код використовує `from __future__ import annotations`, тож працює на 3.8+ (розробляється й тестується на 3.12).

```bash
# 1. Залежності
pip install -r requirements.txt
# або встановити пакет у режимі розробки:
pip install -e .
# (опційно) MP4-відео анімацій без root — додає ffmpeg із пакета imageio-ffmpeg:
pip install -e ".[video]"

# 2. Відтворити всі рисунки й текстові виводи (українською → docs/images/)
python examples/00_intuition.py          # інтуїція: масив + «спливання» за один прохід
python examples/01_intro.py              # основний масив [5, 1, 4, 2, 8, 3] (покроковий розбір)
python examples/02_optimized.py          # рання зупинка: найкращий/гірший випадки + графік
python examples/03_stability.py          # стабільність на масиві з дублікатами
python examples/04_animations.py         # анімації GIF+MP4: сортування в русі
python examples/05_code_walkthrough.py   # панелі «код ↔ масив»
python examples/06_full_walkthrough.py   # повне трасування INTRO (22 кадри) + авто-блок у README

# 3. Те саме англійською (→ docs/images/en/) — додайте аргумент `en`:
python examples/01_intro.py en
python examples/04_animations.py en
```

Сім скриптів разом генерують **38 статичних рисунків** (`.png`), **4 GIF-анімації** (`.gif`) і **4 MP4-відео** (`.mp4`) у [`docs/images/`](docs/images) та друкують текстові виводи в консоль; з аргументом `en` ті самі медіа англійською потрапляють у [`docs/images/en/`](docs/images/en). Приклад `06_full_walkthrough.py` додатково оновлює блок повного трасування в README між маркерами `<!-- WALKTHROUGH:START/END -->` (ідемпотентно). Виконуються за кілька секунд (анімації — до пів хвилини). **MP4** кодуються лише за наявності `ffmpeg` (системного або з `imageio-ffmpeg`); без нього збираються самі GIF — збірка не падає.

Перевірити коректність алгоритму (результати звірено з вбудованим `sorted()`):

```bash
python tests/test_core.py     # коректність ядра (без зовнішніх залежностей)
python tests/test_smoke.py    # smoke: рендер, GIF та i18n не падають (matplotlib, pillow)
# або обидва через pytest (pip install -e ".[dev]"):
pytest
```

Тести `test_core.py` покривають збіг результату наївної та оптимізованої версій із вбудованим `sorted()` (усі навчальні масиви + серія випадкових), стабільність (рівні ключі зберігають порядок), узгодженість журналу подій інструментованої версії, лічильники (найкращий випадок $O(n)$, гірший $O(n^2)$) та крайові випадки (порожній масив, один елемент, усі однакові). Smoke-тести `test_smoke.py` перевіряють, що всі функції малювання і збірка GIF виконуються без помилок, а **всі кириличні підписи мають англійський переклад** (аудит `missing_translations`).

Мінімальне використання як бібліотеки:

```python
from bubble_sort import bubble_sort, bubble_sort_optimized, count_operations

print(bubble_sort([5, 1, 4, 2, 8, 3]))            # [1, 2, 3, 4, 5, 8]
print(bubble_sort_optimized([1, 2, 3, 4, 5, 6]))  # [1, 2, 3, 4, 5, 6] (один прохід)
print(count_operations([6, 5, 4, 3, 2, 1]))       # {'comparisons': 15, 'swaps': 15, 'passes': 5}
```

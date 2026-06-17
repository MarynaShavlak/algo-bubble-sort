# Quick start

[🇺🇦 Українська](USAGE.md)  ·  **🇬🇧 English**

> Part of the documentation of [“Bubble Sort: a step-by-step walkthrough”](README.en.md). This page covers installation and running the examples and tests. For the repository layout see [PROJECT_STRUCTURE.en.md](PROJECT_STRUCTURE.en.md).

> **Python ≥ 3.8 required.** The code uses `from __future__ import annotations`, so it runs on 3.8+ (developed and tested on 3.12).

```bash
# 1. Dependencies
pip install -r requirements.txt
# or install the package in development mode:
pip install -e .
# (optional) MP4 video for the animations without root — adds ffmpeg from imageio-ffmpeg:
pip install -e ".[video]"

# 2. Reproduce all figures and console output (in Ukrainian → docs/images/)
python examples/00_intuition.py          # intuition: the array + the "bubbling" in one pass
python examples/01_intro.py              # the main array [5, 1, 4, 2, 8, 3] (step-by-step)
python examples/02_optimized.py          # early exit: best/worst cases + complexity plot
python examples/03_stability.py          # stability on an array with duplicates
python examples/04_animations.py         # GIF+MP4 animations: sorting in motion
python examples/05_code_walkthrough.py   # code ↔ array panels

# 3. The same in English (→ docs/images/en/) — add the `en` argument:
python examples/01_intro.py en
python examples/04_animations.py en
```

Together the six scripts generate **16 static figures** (`.png`), **4 GIF animations** (`.gif`) and **4 MP4 videos** (`.mp4`) in [`docs/images/`](docs/images) and print console output; with the `en` argument the same media in English go to [`docs/images/en/`](docs/images/en). They run in a few seconds (the animations — up to half a minute). **MP4** is encoded only if `ffmpeg` is available (system-wide or from `imageio-ffmpeg`); without it only the GIFs are built — the build never fails.

Check the algorithm's correctness (results cross-checked against the built-in `sorted()`):

```bash
python tests/test_core.py     # core correctness (no external dependencies)
python tests/test_smoke.py    # smoke: rendering, GIF and i18n do not fail (matplotlib, pillow)
# or both via pytest (pip install -e ".[dev]"):
pytest
```

`test_core.py` covers the match of the naive and optimized versions with the built-in `sorted()` (all learning arrays + a random series), stability (equal keys keep their order), the internal consistency of the instrumented version's event journal, the counters (best case $O(n)$, worst $O(n^2)$) and edge cases (empty array, single element, all equal). The smoke tests in `test_smoke.py` check that every drawing function and the GIF assembly run without errors, and that **all Cyrillic labels have an English translation** (the `missing_translations` audit).

Minimal library usage:

```python
from bubble_sort import bubble_sort, bubble_sort_optimized, count_operations

print(bubble_sort([5, 1, 4, 2, 8, 3]))            # [1, 2, 3, 4, 5, 8]
print(bubble_sort_optimized([1, 2, 3, 4, 5, 6]))  # [1, 2, 3, 4, 5, 6] (one pass)
print(count_operations([6, 5, 4, 3, 2, 1]))       # {'comparisons': 15, 'swaps': 15, 'passes': 5}
```

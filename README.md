# TEXT ANALYZER — Advanced Text Intelligence System

Python web application for the course **Algorithmization and Programming Languages** (group IT3-2601Mcm).
Paste a text or upload a `.txt` file, press **ANALYZE** and get statistics on characters, words, letters, sentences, paragraphs, palindromes, repeated phrases, stop words and more. The same engine also works as a console program.

**Online demo of the interface (GitHub Pages):** https://iliyasl.github.io/Project-Algorithmization/ (the demo runs the analyzer in JavaScript in the browser; the real project is the Python application started with `python main.py`).

## 1. Project overview
The server and all algorithms are written in Python using only the standard library. The interface (HTML, CSS, JavaScript) has a "Motorsport Engineering" look: Racing Red, Matte Black, Carbon Grey, White and Silver. No official Ferrari logos or marks are used.

## 2. Main features
- Text input with live character counter, ANALYZE / CLEAR / PASTE, `.txt` upload (UTF-8 or Windows-1251), light and dark theme.
- 17 general statistics (characters, letters, digits, words, unique words, sentences, paragraphs, averages, commas …).
- Word table with frequency, percentage, sorting (frequency, rarest, A–Z, length), minimum-count filter and word search.
- Letter frequency with bars and a vowel/consonant split.
- Sentence analysis (longest, shortest, length distribution), paragraph analysis, word-length distribution.
- Palindromes, repeated word pairs and triples, stop words, wateriness, keywords.
- Export to TXT, CSV (UTF-8 with BOM) and JSON.
- Languages: English and Russian; Kazakh is supported only with a very small stop-word list.

## 3. Technologies
Python 3.9+ (standard library only), HTML5, CSS3, JavaScript (no frameworks). See `requirements.txt`.

## 4. Project structure
```
TEXT_ANALYZER/
├── main.py            entry point (web or --cli)
├── server.py          http.server + JSON API
├── analyzer.py        class TextAnalyzer
├── models.py          class AnalysisReport
├── algorithms.py      manual algorithms
├── file_handler.py    files, encodings, errors
├── templates/index.html
├── static/css/style.css, static/js/app.js, static/assets/favicon.svg
├── data/stop_words/   en.txt ru.txt kk.txt
├── samples/           english.txt russian.txt kazakh.txt
├── tests/test_analyzer.py
└── docs/              pseudocode.md flowchart.md architecture.md flowcharts/
```

## 5. Installation
1. Install Python 3.9 or newer from python.org (tick "Add Python to PATH").
2. Download or clone the repository and open the folder in a terminal (or in VS Code: File → Open Folder, then Terminal → New Terminal).
3. No `pip install` is needed.

## 6. How to run the website
```
python main.py
```
Open http://127.0.0.1:8000 in a browser. Stop with `Ctrl+C`. Another port: `python main.py --port 8080`.
On some systems use `python3` or `py` instead of `python`.

**Console mode** (uses `input()`): `python main.py --cli`

## 7. How to use
1. Paste text, press **LOAD SAMPLE**, or choose **UPLOAD .TXT** (try files from `samples/`).
2. Pick a language or leave Auto-detect, press **ANALYZE**.
3. Scroll through Engine, Telemetry and Advanced sections; sort and filter the word table; search a word.
4. Use **EXPORT TXT / CSV / JSON** in the Data Report section.

## 8. Algorithms used
Word splitting, word and letter frequency (dictionary), recursive palindrome check, longest/shortest word, **merge sort** (main manual sort) and bubble sort, linear and binary search, sentence splitting, n-grams. Pseudocode: `docs/pseudocode.md`. Flowcharts: `docs/flowcharts/`.

## 9. Course topics implemented
| Topic | Where |
|---|---|
| 1 Variables, types, operators | `analyzer.py` `analyze()` (statistics, percentages) |
| 2 Conditionals | `algorithms.classify_char`, `analyzer.validate` |
| 3 Loops | `count_frequency`, `split_words`, nested loops in `bubble_sort` |
| 4 Functions | all of `algorithms.py` |
| 5 Strings | `split_words`, `normalize_text`, `split_sentences` |
| 6 Lists, 2D lists | frequency tables `[[word, count, percent], …]` |
| 7 Tuples, sets, dictionaries | `count_frequency` (dict), `load_stop_words` (set), `server.EXPORTS` (tuples), `stop_word_info` returns a tuple |
| 8 Manual sorting | `merge_sort`, `bubble_sort` |
| 9 Manual searching | `linear_search`, `binary_search` |
| 10 Recursion | `is_palindrome`, `merge_sort` |
| 11 OOP | `TextAnalyzer`, `AnalysisReport` |
| 12 Exceptions and files | `file_handler.py`, `TextAnalyzerError`, `with open(...)` |

## 10. Testing
```
python -m unittest discover -s tests -v
```
24 tests (algorithms, analyzer, files, HTTP server). Results are listed in the report.

## 11. Team members
Group IT3-2601Mcm: Илияс (Ilyas), Нурлат (Nurlat), Дамир (Damir). Module authors are marked `Student 1/2/3` — replace them with real names.

## 12. Screenshots
Add your own screenshots to `docs/screenshots/` (hero, input, engine, telemetry, advanced, export).

## 13. Future improvements
Better Kazakh stop-word list, phrase palindromes, more export options, language-specific sentence rules.

## Limitations
Words are runs of letters (numbers are not words). Sentences end at `. ! ? …`, so abbreviations may split sentences. Stop-word lists are short; wateriness and keywords are simple frequency heuristics.

## Online interface demo

`docs/demo/` contains a browser-only demo of the interface. The analyzer is ported to JavaScript there (`docs/demo/js/preview-engine.js`), so it works without a server and can be shown with GitHub Pages (Settings -> Pages -> branch `main`, folder `/docs`). The real project is the Python application started with `python main.py`.

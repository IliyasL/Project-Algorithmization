# Architecture

```
Browser (HTML + CSS + JavaScript)
      │  JSON over HTTP
      ▼
server.py  (http.server)  ──►  file_handler.py   read / decode / write files, stop words
      │
      ▼
analyzer.py  class TextAnalyzer ──► algorithms.py  manual algorithms (split, count, sort, search, recursion)
      │
      ▼
models.py   class AnalysisReport  (dict / JSON / CSV / TXT)

main.py  — starts the website (default) or the console mode (--cli)
```

| File | Role |
|---|---|
| `main.py` | Entry point: web server or `--cli` console menu using `input()` |
| `server.py` | HTTP server: pages, static files, API `/api/analyze`, `/api/search`, `/api/export`, `/api/upload` |
| `analyzer.py` | Class `TextAnalyzer`: builds all statistics from the text |
| `models.py` | Class `AnalysisReport`: stores results and converts them to JSON/CSV/TXT |
| `algorithms.py` | Pure functions: tokenizing, counting, merge sort, bubble sort, searches, recursion |
| `file_handler.py` | Safe file reading/writing, encodings (UTF-8, cp1251), `TextAnalyzerError`, stop-word loading |
| `templates/index.html`, `static/` | Interface |
| `data/stop_words/` | `en.txt`, `ru.txt`, `kk.txt` |
| `tests/test_analyzer.py` | 24 automatic tests |

Request flow: the browser sends `{text, language}` → `server.py` creates `TextAnalyzer` → `analyze()` calls functions from `algorithms.py` → returns an `AnalysisReport` → JSON → the page draws tables and charts.

Standard-library modules used: `http.server`, `json`, `csv`, `io`, `os`, `sys`, `urllib.parse` (server), `unittest`, `threading`, `tempfile` (tests only). No third-party packages.

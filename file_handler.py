# Author: Student 3
import os

MAX_BYTES = 5 * 1024 * 1024
BASE_DIR = os.path.dirname(os.path.abspath(__file__))


class TextAnalyzerError(Exception):
    pass


def decode_bytes(raw):
    if len(raw) > MAX_BYTES:
        raise TextAnalyzerError("File is too large (limit is 5 MB).")
    for encoding in ("utf-8-sig", "cp1251"):
        try:
            return raw.decode(encoding)
        except UnicodeDecodeError:
            continue
    raise TextAnalyzerError("Cannot decode the file. Save it as UTF-8 text.")


def read_text_file(path):
    if not path.lower().endswith(".txt"):
        raise TextAnalyzerError("Only .txt files are supported.")
    try:
        with open(path, "rb") as file:
            raw = file.read(MAX_BYTES + 1)
    except FileNotFoundError:
        raise TextAnalyzerError("File not found: " + path)
    except PermissionError:
        raise TextAnalyzerError("No permission to read: " + path)
    except OSError as error:
        raise TextAnalyzerError("Cannot read the file: " + str(error))
    return decode_bytes(raw)


def write_text_file(path, content):
    try:
        with open(path, "w", encoding="utf-8", newline="") as file:
            file.write(content)
    except OSError as error:
        raise TextAnalyzerError("Cannot write the file: " + str(error))


def load_stop_words(language):
    path = os.path.join(BASE_DIR, "data", "stop_words", language + ".txt")
    words = set()
    try:
        with open(path, "r", encoding="utf-8") as file:
            for line in file:
                word = line.strip().lower()
                if word != "":
                    words.add(word)
    except OSError:
        return set()
    return words

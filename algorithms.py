# Author: Student 1

PUNCTUATION = ".,!?;:-—–()[]{}\"'«»“”„…/\\"
SENTENCE_END = ".!?…"
CLOSERS = "\"'»”)"
VOWELS = {
    "en": "aeiouy",
    "ru": "аеёиоуыэюя",
    "kk": "аәеёиіоөұүыэюя",
}
KAZAKH_LETTERS = "әғқңөұүһі"


def is_latin(ch):
    return "a" <= ch.lower() <= "z"


def is_cyrillic(ch):
    return "Ѐ" <= ch <= "ӿ"


def classify_char(ch):
    if ch.isalpha():
        return "letter"
    if ch.isdigit():
        return "digit"
    if ch == " " or ch == "\t":
        return "space"
    if ch == "\n":
        return "line_break"
    if ch in PUNCTUATION:
        return "punctuation"
    return "other"


def count_characters(text):
    counts = {"letter": 0, "digit": 0, "space": 0, "line_break": 0, "punctuation": 0, "other": 0}
    for ch in text:
        counts[classify_char(ch)] += 1
    return counts


def normalize_text(text):
    text = text.replace("\r\n", "\n").replace("\r", "\n")
    lines = text.split("\n")
    clean = []
    for line in lines:
        if line.strip() == "":
            clean.append("")
        else:
            clean.append(line)
    return "\n".join(clean)


def split_words(text):
    words = []
    current = ""
    n = len(text)
    for i in range(n):
        ch = text[i]
        if ch.isalpha():
            current += ch
        elif (ch == "'" or ch == "’" or ch == "-") and current != "" and i + 1 < n and text[i + 1].isalpha():
            current += ch
        else:
            if current != "":
                words.append(current.lower())
                current = ""
    if current != "":
        words.append(current.lower())
    return words


def split_sentences(text):
    text = normalize_text(text)
    sentences = []
    current = ""
    i = 0
    n = len(text)
    while i < n:
        ch = text[i]
        if ch in SENTENCE_END:
            if ch == "." and 0 < i < n - 1 and text[i - 1].isdigit() and text[i + 1].isdigit():
                current += ch
                i += 1
                continue
            j = i
            while j < n and text[j] in SENTENCE_END:
                j += 1
            while j < n and text[j] in CLOSERS:
                j += 1
            current += text[i:j]
            if len(split_words(current)) > 0:
                sentences.append(current.strip())
            current = ""
            i = j
        elif ch == "\n" and i + 1 < n and text[i + 1] == "\n":
            if len(split_words(current)) > 0:
                sentences.append(current.strip())
            current = ""
            i += 1
        else:
            current += ch
            i += 1
    if len(split_words(current)) > 0:
        sentences.append(current.strip())
    return sentences


def split_paragraphs(text):
    text = normalize_text(text)
    paragraphs = []
    current = ""
    for line in text.split("\n"):
        if line == "":
            if current != "":
                paragraphs.append(current)
                current = ""
        elif current == "":
            current = line.strip()
        else:
            current += " " + line.strip()
    if current != "":
        paragraphs.append(current)
    return paragraphs


def count_frequency(items):
    freq = {}
    for item in items:
        if item in freq:
            freq[item] += 1
        else:
            freq[item] = 1
    return freq


def count_letters(text):
    letters = []
    for ch in text:
        if ch.isalpha():
            letters.append(ch.lower())
    return count_frequency(letters)


def dict_to_table(freq):
    table = []
    for key in freq:
        table.append([key, freq[key]])
    return table


def goes_before(a, b, mode):
    if mode == "frequency":
        if a[1] != b[1]:
            return a[1] > b[1]
        return a[0] < b[0]
    if mode == "rare":
        if a[1] != b[1]:
            return a[1] < b[1]
        return a[0] < b[0]
    if mode == "length":
        if len(a[0]) != len(b[0]):
            return len(a[0]) > len(b[0])
        return a[0] < b[0]
    if mode == "shortest":
        if len(a[0]) != len(b[0]):
            return len(a[0]) < len(b[0])
        return a[0] < b[0]
    if mode == "number":
        return int(a[0]) < int(b[0])
    return a[0] < b[0]


def merge(left, right, mode):
    result = []
    i = 0
    j = 0
    while i < len(left) and j < len(right):
        if goes_before(right[j], left[i], mode):
            result.append(right[j])
            j += 1
        else:
            result.append(left[i])
            i += 1
    while i < len(left):
        result.append(left[i])
        i += 1
    while j < len(right):
        result.append(right[j])
        j += 1
    return result


def merge_sort(table, mode):
    if len(table) <= 1:
        return table
    middle = len(table) // 2
    left = merge_sort(table[:middle], mode)
    right = merge_sort(table[middle:], mode)
    return merge(left, right, mode)


def bubble_sort(table, mode):
    rows = table[:]
    n = len(rows)
    for i in range(n - 1):
        swapped = False
        for j in range(n - 1 - i):
            if goes_before(rows[j + 1], rows[j], mode):
                rows[j], rows[j + 1] = rows[j + 1], rows[j]
                swapped = True
        if not swapped:
            break
    return rows


def linear_search(table, word):
    for index in range(len(table)):
        if table[index][0] == word:
            return index
    return -1


def binary_search(sorted_table, word):
    low = 0
    high = len(sorted_table) - 1
    while low <= high:
        middle = (low + high) // 2
        current = sorted_table[middle][0]
        if current == word:
            return middle
        if current < word:
            low = middle + 1
        else:
            high = middle - 1
    return -1


def letters_only(word):
    result = ""
    for ch in word:
        if ch.isalpha():
            result += ch
    return result


def is_palindrome(word):
    if len(word) < 2:
        return True
    if word[0] != word[-1]:
        return False
    return is_palindrome(word[1:-1])


def find_palindromes(unique_words, min_length):
    found = []
    for word in unique_words:
        clean = letters_only(word)
        if len(clean) >= min_length and is_palindrome(clean):
            found.append(word)
    return found


def find_longest(words):
    if len(words) == 0:
        return ""
    best = words[0]
    for word in words:
        if len(word) > len(best):
            best = word
    return best


def find_shortest(words):
    if len(words) == 0:
        return ""
    best = words[0]
    for word in words:
        if len(word) < len(best):
            best = word
    return best


def build_ngrams(words, n):
    grams = []
    for i in range(len(words) - n + 1):
        grams.append(" ".join(words[i:i + n]))
    return grams


def detect_language(text):
    latin = 0
    cyrillic = 0
    special = 0
    for ch in text:
        if is_latin(ch):
            latin += 1
        elif is_cyrillic(ch):
            cyrillic += 1
            if ch.lower() in KAZAKH_LETTERS:
                special += 1
    if latin == 0 and cyrillic == 0:
        return "en"
    if latin >= cyrillic:
        return "en"
    if special >= 2:
        return "kk"
    return "ru"


def sentence_length_buckets(lengths):
    buckets = [["1-5", 0], ["6-10", 0], ["11-15", 0], ["16-20", 0], ["21+", 0]]
    for length in lengths:
        if length <= 5:
            buckets[0][1] += 1
        elif length <= 10:
            buckets[1][1] += 1
        elif length <= 15:
            buckets[2][1] += 1
        elif length <= 20:
            buckets[3][1] += 1
        else:
            buckets[4][1] += 1
    return buckets


def percent(part, whole):
    if whole == 0:
        return 0.0
    return round(part * 100 / whole, 2)


def average(total, count):
    if count == 0:
        return 0.0
    return round(total / count, 2)


def first_column(table):
    values = []
    for row in table:
        values.append(row[0])
    return values

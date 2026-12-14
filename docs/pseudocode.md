# Pseudocode

All algorithms below match the functions in `algorithms.py` and `analyzer.py`.

## 1. Split text into words — `split_words(text)`
```
words = empty list; current = ""
FOR each position i in text:
    ch = text[i]
    IF ch is a letter: current = current + ch
    ELSE IF ch is ' or - AND current is not empty AND next char is a letter: current = current + ch
    ELSE IF current is not empty: add lowercase(current) to words; current = ""
IF current is not empty: add lowercase(current) to words
RETURN words
```
Example: `"Hello, World! 42"` → `["hello", "world"]`. Time: O(n).

## 2. Word frequency — `count_frequency(items)`
```
freq = empty dictionary
FOR each item in items:
    IF item is in freq: freq[item] = freq[item] + 1
    ELSE: freq[item] = 1
RETURN freq
```
Example: `["a","b","a"]` → `{"a":2,"b":1}`. Time: O(n).

## 3. Letter frequency — `count_letters(text)`
```
letters = empty list
FOR each ch in text: IF ch is a letter: add lowercase(ch) to letters
RETURN count_frequency(letters)
```

## 4. Palindrome — `is_palindrome(word)` (recursive)
```
IF length(word) < 2: RETURN True            # base case
IF first letter != last letter: RETURN False
RETURN is_palindrome(word without first and last letter)
```
Example: `"level"` → True, `"python"` → False. Time: O(n).

## 5. Longest word — `find_longest(words)`
```
IF words is empty: RETURN ""
best = words[0]
FOR each word in words: IF length(word) > length(best): best = word
RETURN best
```

## 6. Sort by frequency — `merge_sort(table, mode)` (manual, recursive)
```
IF length(table) <= 1: RETURN table          # base case
middle = length(table) / 2
left  = merge_sort(first half, mode)
right = merge_sort(second half, mode)
RETURN merge(left, right, mode)

merge(left, right):
    result = empty; i = 0; j = 0
    WHILE i < length(left) AND j < length(right):
        IF goes_before(right[j], left[i]): take right[j]; j = j + 1
        ELSE: take left[i]; i = i + 1
    append what is left of left and right
```
Example: `[["b",1],["a",3]]` by frequency → `[["a",3],["b",1]]`. Time: O(n log n). `bubble_sort` (O(n²)) is also implemented for comparison.

## 7. Search for a word — `linear_search(table, word)`
```
FOR index from 0 to length(table) - 1:
    IF table[index][0] == word: RETURN index
RETURN -1
```
Time: O(n). `binary_search` (O(log n)) works on an alphabetically sorted table.

## 8. Sentences — `split_sentences(text)`
```
sentences = empty; current = ""
FOR each character ch (position i):
    IF ch in ". ! ? …":
        IF ch is '.' between two digits: current = current + ch      # 3.14
        ELSE: take the whole run of end marks and closing quotes; add it to current;
              IF current contains a word: add current to sentences; current = ""
    ELSE IF ch is a line break followed by another line break: close current sentence
    ELSE: current = current + ch
IF current contains a word: add current to sentences
RETURN sentences
```
Example: `"Hi there. Pi is 3.14!"` → 2 sentences.

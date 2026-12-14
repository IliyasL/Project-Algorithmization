# Author: Student 1
import algorithms
import file_handler
from models import AnalysisReport

LANGUAGE_NAMES = {
    "en": "English",
    "ru": "Russian",
    "kk": "Kazakh (limited stop-word list)",
}


class TextAnalyzer:
    def __init__(self, text, language="auto", min_palindrome=3):
        if not isinstance(text, str):
            raise file_handler.TextAnalyzerError("Text must be a string.")
        self.text = algorithms.normalize_text(text)
        self.min_palindrome = min_palindrome
        if language == "auto" or language not in algorithms.VOWELS:
            self.language = algorithms.detect_language(self.text)
        else:
            self.language = language
        self.words = algorithms.split_words(self.text)
        self.sentences = algorithms.split_sentences(self.text)
        self.paragraphs = algorithms.split_paragraphs(self.text)

    def validate(self):
        if self.text.strip() == "":
            raise file_handler.TextAnalyzerError("The text is empty. Paste or upload some text first.")
        if len(self.words) == 0:
            raise file_handler.TextAnalyzerError("No words found. The text has no letters.")

    def word_table(self, mode):
        freq = algorithms.count_frequency(self.words)
        table = algorithms.dict_to_table(freq)
        ordered = algorithms.merge_sort(table, mode)
        total = len(self.words)
        result = []
        for row in ordered:
            result.append([row[0], row[1], algorithms.percent(row[1], total)])
        return result

    def letter_table(self):
        freq = algorithms.count_letters(self.text)
        table = algorithms.dict_to_table(freq)
        ordered = algorithms.merge_sort(table, "frequency")
        total = 0
        for row in ordered:
            total += row[1]
        result = []
        for row in ordered:
            result.append([row[0], row[1], algorithms.percent(row[1], total)])
        return result

    def vowel_split(self, letters):
        vowels = algorithms.VOWELS[self.language]
        vowel_count = 0
        consonant_count = 0
        for row in letters:
            if row[0] in vowels:
                vowel_count += row[1]
            elif algorithms.is_latin(row[0]) or algorithms.is_cyrillic(row[0]):
                consonant_count += row[1]
        total = vowel_count + consonant_count
        return {
            "vowels": vowel_count,
            "consonants": consonant_count,
            "vowels_percent": algorithms.percent(vowel_count, total),
            "consonants_percent": algorithms.percent(consonant_count, total),
        }

    def sentence_info(self):
        lengths = []
        for sentence in self.sentences:
            lengths.append(len(algorithms.split_words(sentence)))
        longest_index = 0
        shortest_index = 0
        for i in range(len(lengths)):
            if lengths[i] > lengths[longest_index]:
                longest_index = i
            if lengths[i] < lengths[shortest_index]:
                shortest_index = i
        info = {
            "count": len(self.sentences),
            "average_words": algorithms.average(sum(lengths), len(lengths)),
            "distribution": algorithms.sentence_length_buckets(lengths),
            "longest": "",
            "longest_words": 0,
            "shortest": "",
            "shortest_words": 0,
        }
        if len(lengths) > 0:
            info["longest"] = self.sentences[longest_index]
            info["longest_words"] = lengths[longest_index]
            info["shortest"] = self.sentences[shortest_index]
            info["shortest_words"] = lengths[shortest_index]
        return info

    def paragraph_info(self):
        rows = []
        total_words = 0
        for number in range(len(self.paragraphs)):
            count = len(algorithms.split_words(self.paragraphs[number]))
            total_words += count
            preview = self.paragraphs[number]
            if len(preview) > 70:
                preview = preview[:70] + "..."
            rows.append([number + 1, count, preview])
        return {
            "count": len(self.paragraphs),
            "average_words": algorithms.average(total_words, len(self.paragraphs)),
            "rows": rows,
        }

    def ngram_table(self, n):
        grams = algorithms.build_ngrams(self.words, n)
        freq = algorithms.count_frequency(grams)
        repeated = []
        for key in freq:
            if freq[key] >= 2:
                repeated.append([key, freq[key]])
        return algorithms.merge_sort(repeated, "frequency")[:30]

    def stop_word_info(self, unique_table):
        stop_words = file_handler.load_stop_words(self.language)
        found = []
        stop_total = 0
        for row in unique_table:
            if row[0] in stop_words:
                found.append([row[0], row[1]])
                stop_total += row[1]
        found = algorithms.merge_sort(found, "frequency")
        return {
            "percent": algorithms.percent(stop_total, len(self.words)),
            "stop_words_total": stop_total,
            "stop_words_unique": len(found),
            "list": found[:30],
            "formula": "wateriness = stop-word occurrences / total words * 100",
        }, stop_words

    def keywords(self, unique_table, stop_words):
        result = []
        total = len(self.words)
        for row in unique_table:
            if row[0] not in stop_words and len(row[0]) >= 3:
                result.append([row[0], row[1], algorithms.percent(row[1], total)])
            if len(result) == 10:
                break
        return result

    def length_distribution(self):
        lengths = []
        for word in self.words:
            lengths.append(len(algorithms.letters_only(word)))
        freq = algorithms.count_frequency(lengths)
        table = []
        for key in freq:
            table.append([str(key), freq[key]])
        return algorithms.merge_sort(table, "number")

    def analyze(self):
        self.validate()
        chars = algorithms.count_characters(self.text)
        total_words = len(self.words)
        by_frequency = self.word_table("frequency")
        by_alphabet = self.word_table("alphabet")
        by_length = self.word_table("length")
        by_rare = self.word_table("rare")
        unique_count = len(by_frequency)
        unique_once = []
        repeated = []
        for row in by_frequency:
            if row[1] == 1:
                unique_once.append(row[0])
            else:
                repeated.append([row[0], row[1]])
        letters = self.letter_table()
        letters_total = chars["letter"]
        sentence = self.sentence_info()
        paragraph = self.paragraph_info()
        total_length = 0
        for word in self.words:
            total_length += len(algorithms.letters_only(word))
        commas = self.text.count(",")
        longest = algorithms.find_longest(self.words)
        shortest = algorithms.find_shortest(self.words)
        no_spaces = len(self.text) - chars["space"] - chars["line_break"]
        stats_table = [
            ["Total characters", len(self.text)],
            ["Characters without spaces", no_spaces],
            ["Letters", letters_total],
            ["Digits", chars["digit"]],
            ["Spaces", chars["space"]],
            ["Punctuation marks", chars["punctuation"]],
            ["Total words", total_words],
            ["Unique words", unique_count],
            ["Average word length", algorithms.average(total_length, total_words)],
            ["Longest word", longest],
            ["Shortest word", shortest],
            ["Total sentences", sentence["count"]],
            ["Total paragraphs", paragraph["count"]],
            ["Average sentence length (words)", sentence["average_words"]],
            ["Average paragraph length (words)", paragraph["average_words"]],
            ["Commas", commas],
            ["Average commas per sentence", algorithms.average(commas, sentence["count"])],
        ]
        wateriness, stop_words = self.stop_word_info(by_frequency)
        palindromes = algorithms.find_palindromes(algorithms.first_column(by_frequency), self.min_palindrome)
        longest_words = []
        for row in by_length[:10]:
            longest_words.append([row[0], len(algorithms.letters_only(row[0]))])
        shortest_words = []
        by_short = algorithms.merge_sort(algorithms.dict_to_table(algorithms.count_frequency(self.words)), "shortest")
        for row in by_short[:10]:
            shortest_words.append([row[0], len(algorithms.letters_only(row[0]))])
        data = {
            "language": self.language,
            "language_name": LANGUAGE_NAMES[self.language],
            "stats": {
                "characters": len(self.text),
                "words": total_words,
                "unique_words": unique_count,
                "sentences": sentence["count"],
                "paragraphs": paragraph["count"],
            },
            "stats_table": stats_table,
            "words_frequency": by_frequency,
            "words_alphabet": by_alphabet,
            "words_length": by_length,
            "words_rare": by_rare,
            "unique_once": unique_once,
            "repeated": repeated,
            "longest_words": longest_words,
            "shortest_words": shortest_words,
            "letters": letters,
            "vowel_split": self.vowel_split(letters),
            "sentences": sentence,
            "paragraphs": paragraph,
            "palindromes": palindromes,
            "bigrams": self.ngram_table(2),
            "trigrams": self.ngram_table(3),
            "wateriness": wateriness,
            "keywords": self.keywords(by_frequency, stop_words),
            "length_distribution": self.length_distribution(),
        }
        return AnalysisReport(data)

    def search_word(self, query):
        query = query.strip().lower()
        if query == "":
            raise file_handler.TextAnalyzerError("Enter a word to search.")
        table = algorithms.dict_to_table(algorithms.count_frequency(self.words))
        index = algorithms.linear_search(table, query)
        if index == -1:
            return {"word": query, "found": False, "count": 0, "percent": 0.0, "rank": 0}
        count = table[index][1]
        ranked = algorithms.merge_sort(table, "frequency")
        rank = algorithms.linear_search(ranked, query) + 1
        return {
            "word": query,
            "found": True,
            "count": count,
            "percent": algorithms.percent(count, len(self.words)),
            "rank": rank,
        }


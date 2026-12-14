# Author: Student 3
import json
import os
import sys
import tempfile
import threading
import unittest
import urllib.error
import urllib.request

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import algorithms
import file_handler
import server
from analyzer import TextAnalyzer


def stat(report, label):
    for row in report.get("stats_table"):
        if row[0] == label:
            return row[1]
    raise KeyError(label)


class TestAlgorithms(unittest.TestCase):
    def test_t01_split_words_normal(self):
        self.assertEqual(algorithms.split_words("Hello, World! It's well-known."), ["hello", "world", "it's", "well-known"])

    def test_t02_empty_and_punctuation_only(self):
        self.assertEqual(algorithms.split_words(""), [])
        self.assertEqual(algorithms.split_words("   ... !!! ,,, \n\n"), [])
        self.assertEqual(algorithms.split_sentences("   ... !!! "), [])

    def test_t03_manual_sort_matches_builtin(self):
        freq = algorithms.count_frequency("b a c a b a d e e e e".split())
        table = algorithms.dict_to_table(freq)
        expected = sorted(table, key=lambda r: (-r[1], r[0]))
        self.assertEqual(algorithms.merge_sort(table, "frequency"), expected)
        self.assertEqual(algorithms.bubble_sort(table, "frequency"), expected)
        self.assertEqual(algorithms.merge_sort(table, "alphabet"), sorted(table, key=lambda r: r[0]))

    def test_t04_searches(self):
        table = [["apple", 2], ["banana", 1], ["cherry", 5]]
        self.assertEqual(algorithms.linear_search(table, "banana"), 1)
        self.assertEqual(algorithms.linear_search(table, "kiwi"), -1)
        self.assertEqual(algorithms.binary_search(table, "cherry"), 2)
        self.assertEqual(algorithms.binary_search(table, "kiwi"), -1)

    def test_t05_recursive_palindrome(self):
        self.assertTrue(algorithms.is_palindrome("level"))
        self.assertTrue(algorithms.is_palindrome("шалаш"))
        self.assertFalse(algorithms.is_palindrome("python"))
        self.assertTrue(algorithms.is_palindrome(""))
        self.assertEqual(algorithms.find_palindromes(["a", "noon", "tree", "anna"], 3), ["noon", "anna"])

    def test_t06_sentences_and_paragraphs(self):
        text = "First one. Second one! Is it third? Pi is 3.14 here.\n\nNew paragraph\n\nLast"
        self.assertEqual(len(algorithms.split_sentences(text)), 6)
        self.assertEqual(len(algorithms.split_paragraphs(text)), 3)

    def test_t07_language_detection(self):
        self.assertEqual(algorithms.detect_language("Hello world"), "en")
        self.assertEqual(algorithms.detect_language("Привет мир"), "ru")
        self.assertEqual(algorithms.detect_language("Қазақстан әдемі ел"), "kk")


class TestAnalyzer(unittest.TestCase):
    def test_t08_normal_english(self):
        r = TextAnalyzer("The cat and the dog. The end!", "en").analyze()
        self.assertEqual(stat(r, "Total words"), 7)
        self.assertEqual(stat(r, "Unique words"), 5)
        self.assertEqual(stat(r, "Total sentences"), 2)
        self.assertEqual(r.get("words_frequency")[0], ["the", 3, 42.86])

    def test_t09_single_word(self):
        r = TextAnalyzer("Python").analyze()
        self.assertEqual(stat(r, "Total words"), 1)
        self.assertEqual(stat(r, "Longest word"), "python")
        self.assertEqual(stat(r, "Total sentences"), 1)

    def test_t10_repeated_words_and_ngrams(self):
        r = TextAnalyzer("go go go stop go go", "en").analyze()
        self.assertEqual(r.get("words_frequency")[0], ["go", 5, 83.33])
        self.assertEqual(r.get("bigrams")[0], ["go go", 3])
        self.assertEqual(r.get("trigrams"), [])

    def test_t11_digits(self):
        r = TextAnalyzer("Room 101 costs 3.14 dollars").analyze()
        self.assertEqual(stat(r, "Digits"), 6)
        self.assertEqual(stat(r, "Total words"), 3)
        self.assertEqual(stat(r, "Total sentences"), 1)

    def test_t12_russian(self):
        r = TextAnalyzer("Шалаш и казак. Радар видит шалаш!").analyze()
        self.assertEqual(r.get("language"), "ru")
        self.assertEqual(stat(r, "Total words"), 6)
        self.assertIn("шалаш", r.get("palindromes"))
        self.assertIn("казак", r.get("palindromes"))

    def test_t13_kazakh_characters(self):
        r = TextAnalyzer("Қазақстан әдемі ел. Әдемі ел!").analyze()
        self.assertEqual(r.get("language"), "kk")
        self.assertEqual(stat(r, "Total words"), 5)
        self.assertEqual(r.get("words_frequency")[0], ["ел", 2, 40.0])
        self.assertEqual(r.get("words_frequency")[1], ["әдемі", 2, 40.0])

    def test_t14_large_text(self):
        text = "alpha beta gamma delta alpha. " * 20000
        r = TextAnalyzer(text, "en").analyze()
        self.assertEqual(stat(r, "Total words"), 100000)
        self.assertEqual(stat(r, "Total sentences"), 20000)
        self.assertEqual(r.get("words_frequency")[0], ["alpha", 40000, 40.0])

    def test_t15_invalid_input(self):
        with self.assertRaises(file_handler.TextAnalyzerError):
            TextAnalyzer("   \n  ").analyze()
        with self.assertRaises(file_handler.TextAnalyzerError):
            TextAnalyzer("123 456 !!!").analyze()
        with self.assertRaises(file_handler.TextAnalyzerError):
            TextAnalyzer(12345)

    def test_t16_search(self):
        a = TextAnalyzer("red blue red green red blue")
        self.assertEqual(a.search_word("RED"), {"word": "red", "found": True, "count": 3, "percent": 50.0, "rank": 1})
        self.assertFalse(a.search_word("pink")["found"])
        with self.assertRaises(file_handler.TextAnalyzerError):
            a.search_word("  ")

    def test_t17_wateriness_formula(self):
        r = TextAnalyzer("the cat the dog", "en").analyze()
        self.assertEqual(r.get("wateriness")["percent"], 50.0)

    def test_t18_exports(self):
        r = TextAnalyzer("Привет мир, привет!").analyze()
        self.assertIn("привет", r.to_json())
        self.assertTrue(r.to_csv().startswith("section,name,value,percent"))
        self.assertIn("TEXT ANALYZER REPORT", r.to_text())
        self.assertEqual(json.loads(r.to_json())["stats"]["words"], 3)


class TestFiles(unittest.TestCase):
    def test_t19_file_errors(self):
        with self.assertRaises(file_handler.TextAnalyzerError):
            file_handler.read_text_file("no_such_file.txt")
        with self.assertRaises(file_handler.TextAnalyzerError):
            file_handler.read_text_file("notes.pdf")

    def test_t20_file_roundtrip_and_encodings(self):
        with tempfile.TemporaryDirectory() as folder:
            path = os.path.join(folder, "sample.txt")
            file_handler.write_text_file(path, "Қазақстан Привет")
            self.assertEqual(file_handler.read_text_file(path), "Қазақстан Привет")
        self.assertEqual(file_handler.decode_bytes("Привет".encode("cp1251")), "Привет")
        with self.assertRaises(file_handler.TextAnalyzerError):
            file_handler.decode_bytes(b"x" * (file_handler.MAX_BYTES + 1))


class TestServer(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.httpd = server.create_server("127.0.0.1", 0)
        cls.port = cls.httpd.server_address[1]
        cls.thread = threading.Thread(target=cls.httpd.serve_forever, daemon=True)
        cls.thread.start()

    @classmethod
    def tearDownClass(cls):
        cls.httpd.shutdown()
        cls.httpd.server_close()

    def call(self, path, data=None, raw=None):
        url = "http://127.0.0.1:" + str(self.port) + path
        body = raw if raw is not None else (json.dumps(data).encode("utf-8") if data is not None else None)
        request = urllib.request.Request(url, data=body, method="POST" if body is not None else "GET")
        try:
            with urllib.request.urlopen(request) as response:
                return response.status, response.read(), response.headers
        except urllib.error.HTTPError as error:
            return error.code, error.read(), error.headers

    def test_t21_pages(self):
        status, body, _ = self.call("/")
        self.assertEqual(status, 200)
        self.assertIn(b"TEXT", body)
        self.assertEqual(self.call("/static/css/style.css")[0], 200)
        self.assertEqual(self.call("/static/js/app.js")[0], 200)
        self.assertEqual(self.call("/missing")[0], 404)

    def test_t22_api_analyze_and_errors(self):
        status, body, _ = self.call("/api/analyze", {"text": "one two two", "language": "en"})
        self.assertEqual(status, 200)
        self.assertEqual(json.loads(body)["stats"]["words"], 3)
        status, body, _ = self.call("/api/analyze", {"text": ""})
        self.assertEqual(status, 400)
        self.assertIn("empty", json.loads(body)["error"])
        self.assertEqual(self.call("/api/analyze", raw=b"not json")[0], 400)

    def test_t23_api_search_export_upload(self):
        status, body, _ = self.call("/api/search", {"text": "a b a", "word": "a"})
        self.assertEqual(json.loads(body)["count"], 2)
        for kind in ("txt", "csv", "json"):
            status, body, headers = self.call("/api/export", {"text": "Привет мир", "format": kind})
            self.assertEqual(status, 200)
            self.assertIn("attachment", headers["Content-Disposition"])
        self.assertEqual(self.call("/api/export", {"text": "x y", "format": "xml"})[0], 400)
        status, body, _ = self.call("/api/upload", raw="Қазақ тілі".encode("utf-8"))
        self.assertEqual(json.loads(body)["text"], "Қазақ тілі")

    def test_t24_path_traversal_blocked(self):
        import http.client
        connection = http.client.HTTPConnection("127.0.0.1", self.port)
        connection.request("GET", "/static/../server.py")
        self.assertEqual(connection.getresponse().status, 403)
        connection.close()


if __name__ == "__main__":
    unittest.main(verbosity=2)

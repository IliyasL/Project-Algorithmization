# Author: Student 3
import sys

import file_handler
from analyzer import TextAnalyzer


def show_table(title, rows, limit=15):
    print("\n" + title)
    print("-" * 40)
    for row in rows[:limit]:
        print("  " + str(row[0]).ljust(22) + str(row[1]).rjust(6))


def read_multiline():
    print("Type or paste the text. Finish with an empty line:")
    lines = []
    while True:
        try:
            line = input()
        except EOFError:
            break
        if line == "":
            break
        lines.append(line)
    return "\n".join(lines)


def cli():
    text = ""
    while True:
        print("\n" + "=" * 44)
        print("TEXT ANALYZER (console mode)")
        print("=" * 44)
        print("Current text: " + str(len(text)) + " characters")
        print("1. Enter text")
        print("2. Load a TXT file")
        print("3. General statistics")
        print("4. Word frequency")
        print("5. Letter frequency")
        print("6. Palindromes")
        print("7. Search for a word")
        print("8. Export report (txt / csv / json)")
        print("0. Exit")
        choice = input("Your choice: ").strip()
        try:
            if choice == "0":
                print("Goodbye!")
                return
            elif choice == "1":
                text = read_multiline()
            elif choice == "2":
                text = file_handler.read_text_file(input("Path to .txt file: ").strip())
                print("Loaded " + str(len(text)) + " characters.")
            elif choice in ("3", "4", "5", "6", "8"):
                report = TextAnalyzer(text).analyze()
                if choice == "3":
                    for label, value in report.get("stats_table"):
                        print("  " + label.ljust(34) + str(value))
                elif choice == "4":
                    show_table("TOP WORDS", report.get("words_frequency"))
                elif choice == "5":
                    show_table("TOP LETTERS", report.get("letters"))
                elif choice == "6":
                    found = report.get("palindromes")
                    print("Palindromes: " + (", ".join(found) if found else "none"))
                else:
                    kind = input("Format (txt / csv / json): ").strip().lower()
                    if kind not in ("txt", "csv", "json"):
                        print("Unknown format.")
                        continue
                    content = {"txt": report.to_text, "csv": report.to_csv, "json": report.to_json}[kind]()
                    name = "text_analyzer_report." + kind
                    file_handler.write_text_file(name, content)
                    print("Saved: " + name)
            elif choice == "7":
                word = input("Word to find: ")
                result = TextAnalyzer(text).search_word(word)
                if result["found"]:
                    print("'" + result["word"] + "': " + str(result["count"]) + " times, "
                          + str(result["percent"]) + "%, rank " + str(result["rank"]))
                else:
                    print("'" + result["word"] + "' was not found.")
            else:
                print("Please choose a number from the menu.")
        except file_handler.TextAnalyzerError as error:
            print("Error: " + str(error))


def web(port):
    import server
    server.run("127.0.0.1", port)


def main():
    args = sys.argv[1:]
    if "--cli" in args:
        cli()
        return
    port = 8000
    if "--port" in args:
        try:
            port = int(args[args.index("--port") + 1])
        except (ValueError, IndexError):
            print("Usage: python main.py [--port 8000] | python main.py --cli")
            return
    web(port)


if __name__ == "__main__":
    main()

# Author: Student 2
import csv
import io
import json


class AnalysisReport:
    def __init__(self, data):
        self.data = data

    def get(self, key):
        return self.data[key]

    def to_dict(self):
        return self.data

    def to_json(self):
        return json.dumps(self.data, ensure_ascii=False, indent=2)

    def to_text(self):
        d = self.data
        s = d["stats"]
        lines = []
        lines.append("TEXT ANALYZER REPORT")
        lines.append("=" * 50)
        lines.append("Language: " + d["language_name"])
        lines.append("")
        lines.append("GENERAL STATISTICS")
        for label, value in d["stats_table"]:
            lines.append("  " + label.ljust(28) + str(value))
        lines.append("")
        lines.append("TOP WORDS")
        for row in d["words_frequency"][:20]:
            lines.append("  " + row[0].ljust(24) + str(row[1]).rjust(5) + "  " + str(row[2]) + "%")
        lines.append("")
        lines.append("TOP LETTERS")
        for row in d["letters"][:15]:
            lines.append("  " + row[0].ljust(6) + str(row[1]).rjust(6) + "  " + str(row[2]) + "%")
        lines.append("")
        lines.append("PALINDROMES: " + (", ".join(d["palindromes"]) if d["palindromes"] else "none"))
        lines.append("KEYWORDS: " + (", ".join([k[0] for k in d["keywords"]]) if d["keywords"] else "none"))
        lines.append("WATERINESS: " + str(d["wateriness"]["percent"]) + "%")
        lines.append("")
        lines.append("Heuristic analysis; see README for limitations.")
        return "\n".join(lines) + "\n"

    def to_csv(self):
        d = self.data
        buffer = io.StringIO()
        writer = csv.writer(buffer, lineterminator="\n")
        writer.writerow(["section", "name", "value", "percent"])
        for label, value in d["stats_table"]:
            writer.writerow(["stats", label, value, ""])
        for row in d["words_frequency"]:
            writer.writerow(["word", row[0], row[1], row[2]])
        for row in d["letters"]:
            writer.writerow(["letter", row[0], row[1], row[2]])
        for row in d["bigrams"]:
            writer.writerow(["bigram", row[0], row[1], ""])
        for row in d["trigrams"]:
            writer.writerow(["trigram", row[0], row[1], ""])
        return buffer.getvalue()

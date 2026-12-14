(function () {
  "use strict";
  var STOP = {"en": ["a", "about", "above", "after", "again", "all", "also", "am", "an", "and", "any", "are", "as", "at", "be", "because", "been", "before", "being", "below", "between", "both", "but", "by", "can", "could", "did", "do", "does", "doing", "down", "during", "each", "few", "for", "from", "further", "had", "has", "have", "having", "he", "her", "here", "hers", "him", "his", "how", "i", "if", "in", "into", "is", "it", "its", "just", "me", "more", "most", "my", "no", "nor", "not", "now", "of", "off", "on", "once", "only", "or", "other", "our", "ours", "out", "over", "own", "same", "she", "should", "so", "some", "such", "than", "that", "the", "their", "theirs", "them", "then", "there", "these", "they", "this", "those", "through", "to", "too", "under", "until", "up", "very", "was", "we", "were", "what", "when", "where", "which", "while", "who", "whom", "why", "will", "with", "would", "you", "your", "yours"], "ru": ["а", "без", "более", "больше", "будет", "будто", "бы", "был", "была", "были", "было", "быть", "в", "вам", "вас", "вдруг", "ведь", "во", "вот", "впрочем", "все", "всегда", "всего", "всех", "всю", "вы", "где", "да", "даже", "два", "для", "до", "другой", "его", "ее", "ей", "ему", "если", "есть", "еще", "ж", "же", "за", "зачем", "здесь", "и", "из", "или", "им", "иногда", "их", "к", "как", "какая", "какой", "когда", "конечно", "кто", "куда", "ли", "лучше", "между", "меня", "мне", "много", "может", "можно", "мой", "моя", "мы", "на", "над", "надо", "наконец", "нас", "не", "него", "нее", "ней", "нельзя", "нет", "ни", "нибудь", "никогда", "ним", "них", "ничего", "но", "ну", "о", "об", "один", "он", "она", "они", "опять", "от", "перед", "по", "под", "после", "потом", "потому", "почти", "при", "про", "раз", "разве", "с", "сам", "свою", "себе", "себя", "сейчас", "со", "совсем", "так", "такой", "там", "тебя", "тем", "теперь", "то", "тогда", "того", "тоже", "только", "том", "тот", "три", "тут", "ты", "у", "уж", "уже", "хорошо", "хоть", "чего", "чем", "через", "что", "чтоб", "чтобы", "чуть", "эти", "этого", "этой", "этом", "этот", "эту", "я"], "kk": ["арқылы", "ба", "бар", "бе", "бен", "болды", "болып", "біз", "бір", "бірақ", "бұл", "да", "де", "дейін", "деп", "егер", "екен", "емес", "ең", "жоқ", "және", "кейін", "ма", "ме", "мен", "не", "немесе", "ол", "олар", "осы", "па", "пе", "пен", "себебі", "сен", "сияқты", "сол", "сонда", "сіз", "та", "те", "тек", "туралы", "ғана", "қана", "үшін", "әр", "өте"]};
  var PUNCT = ".,!?;:-—–()[]{}\"'«»“”„…/\\";
  var SENT_END = ".!?…";
  var CLOSERS = "\"'»”)";
  var VOWELS = { en: "aeiouy", ru: "аеёиоуыэюя", kk: "аәеёиіоөұүыэюя" };
  var KK = "әғқңөұүһі";
  var NAMES = { en: "English", ru: "Russian", kk: "Kazakh (limited stop-word list)" };

  function chars(s) { return Array.from(s); }
  function isAlpha(c) { return /^\p{L}$/u.test(c); }
  function isDigit(c) { return /^\p{Nd}$/u.test(c); }
  function isLatin(c) { var l = c.toLowerCase(); return l >= "a" && l <= "z" && l.length === 1; }
  function isCyr(c) { return c >= "Ѐ" && c <= "ӿ"; }
  function round2(x) {
    var v = x * 100, f = Math.floor(v), d = v - f, r;
    if (Math.abs(d - 0.5) < 1e-9) r = (f % 2 === 0) ? f : f + 1; else r = Math.round(v);
    return r / 100;
  }
  function percent(p, w) { return w === 0 ? 0 : round2(p * 100 / w); }
  function average(t, c) { return c === 0 ? 0 : round2(t / c); }
  function cmp(a, b) { return a < b; }

  function classify(c) {
    if (isAlpha(c)) return "letter";
    if (isDigit(c)) return "digit";
    if (c === " " || c === "\t") return "space";
    if (c === "\n") return "line_break";
    if (PUNCT.indexOf(c) >= 0) return "punctuation";
    return "other";
  }
  function normalize(t) {
    t = t.replace(/\r\n/g, "\n").replace(/\r/g, "\n");
    return t.split("\n").map(function (l) { return l.trim() === "" ? "" : l; }).join("\n");
  }
  function splitWords(text) {
    var cs = chars(text), n = cs.length, words = [], cur = "", i, ch;
    for (i = 0; i < n; i++) {
      ch = cs[i];
      if (isAlpha(ch)) cur += ch;
      else if ((ch === "'" || ch === "’" || ch === "-") && cur !== "" && i + 1 < n && isAlpha(cs[i + 1])) cur += ch;
      else if (cur !== "") { words.push(cur.toLowerCase()); cur = ""; }
    }
    if (cur !== "") words.push(cur.toLowerCase());
    return words;
  }
  function pyStrip(s) { return s.replace(/^[\s\u001c-\u001f\u0085]+|[\s\u001c-\u001f\u0085]+$/g, ""); }
  function splitSentences(text) {
    var cs = chars(normalize(text)), n = cs.length, out = [], cur = "", i = 0, j, ch;
    while (i < n) {
      ch = cs[i];
      if (SENT_END.indexOf(ch) >= 0) {
        if (ch === "." && i > 0 && i < n - 1 && isDigit(cs[i - 1]) && isDigit(cs[i + 1])) { cur += ch; i++; continue; }
        j = i;
        while (j < n && SENT_END.indexOf(cs[j]) >= 0) j++;
        while (j < n && CLOSERS.indexOf(cs[j]) >= 0) j++;
        cur += cs.slice(i, j).join("");
        if (splitWords(cur).length > 0) out.push(pyStrip(cur));
        cur = ""; i = j;
      } else if (ch === "\n" && i + 1 < n && cs[i + 1] === "\n") {
        if (splitWords(cur).length > 0) out.push(pyStrip(cur));
        cur = ""; i++;
      } else { cur += ch; i++; }
    }
    if (splitWords(cur).length > 0) out.push(pyStrip(cur));
    return out;
  }
  function splitParagraphs(text) {
    var out = [], cur = "", lines = normalize(text).split("\n"), k, line;
    for (k = 0; k < lines.length; k++) {
      line = lines[k];
      if (line === "") { if (cur !== "") { out.push(cur); cur = ""; } }
      else if (cur === "") cur = pyStrip(line);
      else cur += " " + pyStrip(line);
    }
    if (cur !== "") out.push(cur);
    return out;
  }
  function countFreq(items) {
    var m = new Map(), i;
    for (i = 0; i < items.length; i++) m.set(items[i], (m.get(items[i]) || 0) + 1);
    return m;
  }
  function toTable(m) { var t = []; m.forEach(function (v, k) { t.push([k, v]); }); return t; }
  function lenOf(s) { return chars(s).length; }
  function before(a, b, mode) {
    if (mode === "frequency") return a[1] !== b[1] ? a[1] > b[1] : a[0] < b[0];
    if (mode === "rare") return a[1] !== b[1] ? a[1] < b[1] : a[0] < b[0];
    if (mode === "length") return lenOf(a[0]) !== lenOf(b[0]) ? lenOf(a[0]) > lenOf(b[0]) : a[0] < b[0];
    if (mode === "shortest") return lenOf(a[0]) !== lenOf(b[0]) ? lenOf(a[0]) < lenOf(b[0]) : a[0] < b[0];
    if (mode === "number") return parseInt(a[0], 10) < parseInt(b[0], 10);
    return a[0] < b[0];
  }
  function merge(l, r, mode) {
    var res = [], i = 0, j = 0;
    while (i < l.length && j < r.length) {
      if (before(r[j], l[i], mode)) res.push(r[j++]); else res.push(l[i++]);
    }
    while (i < l.length) res.push(l[i++]);
    while (j < r.length) res.push(r[j++]);
    return res;
  }
  function mergeSort(t, mode) {
    if (t.length <= 1) return t;
    var mid = Math.floor(t.length / 2);
    return merge(mergeSort(t.slice(0, mid), mode), mergeSort(t.slice(mid), mode), mode);
  }
  function linearSearch(t, w) { for (var i = 0; i < t.length; i++) if (t[i][0] === w) return i; return -1; }
  function lettersOnly(w) { return chars(w).filter(isAlpha).join(""); }
  function isPal(w) {
    var c = chars(w);
    if (c.length < 2) return true;
    if (c[0] !== c[c.length - 1]) return false;
    return isPal(c.slice(1, -1).join(""));
  }
  function ngrams(words, n) { var g = [], i; for (i = 0; i < words.length - n + 1; i++) g.push(words.slice(i, i + n).join(" ")); return g; }
  function detect(text) {
    var la = 0, cy = 0, sp = 0;
    chars(text).forEach(function (c) {
      if (isLatin(c)) la++;
      else if (isCyr(c)) { cy++; if (KK.indexOf(c.toLowerCase()) >= 0) sp++; }
    });
    if (la === 0 && cy === 0) return "en";
    if (la >= cy) return "en";
    return sp >= 2 ? "kk" : "ru";
  }
  function buckets(lengths) {
    var b = [["1-5", 0], ["6-10", 0], ["11-15", 0], ["16-20", 0], ["21+", 0]];
    lengths.forEach(function (n) { b[n <= 5 ? 0 : n <= 10 ? 1 : n <= 15 ? 2 : n <= 20 ? 3 : 4][1]++; });
    return b;
  }
  function Err(m) { var e = new Error(m); e.isApp = true; return e; }

  function Analyzer(text, language) {
    if (typeof text !== "string") throw Err("Text must be a string.");
    this.text = normalize(text);
    this.language = (!language || language === "auto" || !VOWELS[language]) ? detect(this.text) : language;
    this.words = splitWords(this.text);
    this.sentences = splitSentences(this.text);
    this.paragraphs = splitParagraphs(this.text);
  }
  var P = Analyzer.prototype;
  P.validate = function () {
    if (this.text.trim() === "") throw Err("The text is empty. Paste or upload some text first.");
    if (this.words.length === 0) throw Err("No words found. The text has no letters.");
  };
  P.wordTable = function (mode) {
    var total = this.words.length;
    return mergeSort(toTable(countFreq(this.words)), mode).map(function (r) { return [r[0], r[1], percent(r[1], total)]; });
  };
  P.letterTable = function () {
    var ls = chars(this.text).filter(isAlpha).map(function (c) { return c.toLowerCase(); });
    var ord = mergeSort(toTable(countFreq(ls)), "frequency"), tot = 0;
    ord.forEach(function (r) { tot += r[1]; });
    return ord.map(function (r) { return [r[0], r[1], percent(r[1], tot)]; });
  };
  P.vowelSplit = function (letters) {
    var v = VOWELS[this.language], vc = 0, cc = 0;
    letters.forEach(function (r) {
      if (v.indexOf(r[0]) >= 0) vc += r[1]; else if (isLatin(r[0]) || isCyr(r[0])) cc += r[1];
    });
    var t = vc + cc;
    return { vowels: vc, consonants: cc, vowels_percent: percent(vc, t), consonants_percent: percent(cc, t) };
  };
  P.sentenceInfo = function () {
    var lens = this.sentences.map(function (s) { return splitWords(s).length; }), li = 0, si = 0, i, sum = 0;
    for (i = 0; i < lens.length; i++) { sum += lens[i]; if (lens[i] > lens[li]) li = i; if (lens[i] < lens[si]) si = i; }
    var info = { count: this.sentences.length, average_words: average(sum, lens.length), distribution: buckets(lens),
      longest: "", longest_words: 0, shortest: "", shortest_words: 0 };
    if (lens.length > 0) { info.longest = this.sentences[li]; info.longest_words = lens[li]; info.shortest = this.sentences[si]; info.shortest_words = lens[si]; }
    return info;
  };
  P.paragraphInfo = function () {
    var rows = [], tw = 0, i, c, pv;
    for (i = 0; i < this.paragraphs.length; i++) {
      c = splitWords(this.paragraphs[i]).length; tw += c;
      pv = this.paragraphs[i];
      if (lenOf(pv) > 70) pv = chars(pv).slice(0, 70).join("") + "...";
      rows.push([i + 1, c, pv]);
    }
    return { count: this.paragraphs.length, average_words: average(tw, this.paragraphs.length), rows: rows };
  };
  P.ngramTable = function (n) {
    var f = countFreq(ngrams(this.words, n)), rep = [];
    f.forEach(function (v, k) { if (v >= 2) rep.push([k, v]); });
    return mergeSort(rep, "frequency").slice(0, 30);
  };
  P.stopInfo = function (uniq) {
    var sw = new Set(STOP[this.language] || []), found = [], tot = 0;
    uniq.forEach(function (r) { if (sw.has(r[0])) { found.push([r[0], r[1]]); tot += r[1]; } });
    found = mergeSort(found, "frequency");
    return [{ percent: percent(tot, this.words.length), stop_words_total: tot, stop_words_unique: found.length,
      list: found.slice(0, 30), formula: "wateriness = stop-word occurrences / total words * 100" }, sw];
  };
  P.keywords = function (uniq, sw) {
    var res = [], total = this.words.length, i, r;
    for (i = 0; i < uniq.length; i++) {
      r = uniq[i];
      if (!sw.has(r[0]) && lenOf(r[0]) >= 3) res.push([r[0], r[1], percent(r[1], total)]);
      if (res.length === 10) break;
    }
    return res;
  };
  P.lengthDist = function () {
    var ls = this.words.map(function (w) { return lenOf(lettersOnly(w)); }), t = [];
    countFreq(ls).forEach(function (v, k) { t.push([String(k), v]); });
    return mergeSort(t, "number");
  };
  P.analyze = function () {
    this.validate();
    var cc = { letter: 0, digit: 0, space: 0, line_break: 0, punctuation: 0, other: 0 };
    var tcs = chars(this.text);
    tcs.forEach(function (c) { cc[classify(c)]++; });
    var tw = this.words.length, byF = this.wordTable("frequency"), byA = this.wordTable("alphabet"),
      byL = this.wordTable("length"), byR = this.wordTable("rare"), once = [], rep = [];
    byF.forEach(function (r) { if (r[1] === 1) once.push(r[0]); else rep.push([r[0], r[1]]); });
    var letters = this.letterTable(), sen = this.sentenceInfo(), par = this.paragraphInfo(), totLen = 0;
    this.words.forEach(function (w) { totLen += lenOf(lettersOnly(w)); });
    var commas = this.text.split(",").length - 1;
    var longest = "", shortest = "";
    if (tw) { longest = shortest = this.words[0]; this.words.forEach(function (w) {
      if (lenOf(w) > lenOf(longest)) longest = w; if (lenOf(w) < lenOf(shortest)) shortest = w; }); }
    var noSp = tcs.length - cc.space - cc.line_break;
    var stats = [["Total characters", tcs.length], ["Characters without spaces", noSp], ["Letters", cc.letter],
      ["Digits", cc.digit], ["Spaces", cc.space], ["Punctuation marks", cc.punctuation], ["Total words", tw],
      ["Unique words", byF.length], ["Average word length", average(totLen, tw)], ["Longest word", longest],
      ["Shortest word", shortest], ["Total sentences", sen.count], ["Total paragraphs", par.count],
      ["Average sentence length (words)", sen.average_words], ["Average paragraph length (words)", par.average_words],
      ["Commas", commas], ["Average commas per sentence", average(commas, sen.count)]];
    var st = this.stopInfo(byF), uniqWords = byF.map(function (r) { return r[0]; }), pals = [];
    uniqWords.forEach(function (w) { var c = lettersOnly(w); if (lenOf(c) >= 3 && isPal(c)) pals.push(w); });
    var lw = byL.slice(0, 10).map(function (r) { return [r[0], lenOf(lettersOnly(r[0]))]; });
    var byS = mergeSort(toTable(countFreq(this.words)), "shortest");
    var sw = byS.slice(0, 10).map(function (r) { return [r[0], lenOf(lettersOnly(r[0]))]; });
    return {
      language: this.language, language_name: NAMES[this.language],
      stats: { characters: tcs.length, words: tw, unique_words: byF.length, sentences: sen.count, paragraphs: par.count },
      stats_table: stats, words_frequency: byF, words_alphabet: byA, words_length: byL, words_rare: byR,
      unique_once: once, repeated: rep, longest_words: lw, shortest_words: sw, letters: letters,
      vowel_split: this.vowelSplit(letters), sentences: sen, paragraphs: par, palindromes: pals,
      bigrams: this.ngramTable(2), trigrams: this.ngramTable(3), wateriness: st[0],
      keywords: this.keywords(byF, st[1]), length_distribution: this.lengthDist()
    };
  };
  P.search = function (q) {
    q = pyStrip(q).toLowerCase();
    if (q === "") throw Err("Enter a word to search.");
    var t = toTable(countFreq(this.words)), i = linearSearch(t, q);
    if (i === -1) return { word: q, found: false, count: 0, percent: 0, rank: 0 };
    var c = t[i][1], ranked = mergeSort(t, "frequency");
    return { word: q, found: true, count: c, percent: percent(c, this.words.length), rank: linearSearch(ranked, q) + 1 };
  };

  function toText(d) {
    function ljust(s, n) { s = String(s); while (Array.from(s).length < n) s += " "; return s; }
    function rjust(s, n) { s = String(s); while (Array.from(s).length < n) s = " " + s; return s; }
    var L = ["TEXT ANALYZER REPORT", "==================================================", "Language: " + d.language_name, "", "GENERAL STATISTICS"];
    d.stats_table.forEach(function (r) { L.push("  " + ljust(r[0], 28) + r[1]); });
    L.push("", "TOP WORDS");
    d.words_frequency.slice(0, 20).forEach(function (r) { L.push("  " + ljust(r[0], 24) + rjust(r[1], 5) + "  " + r[2] + "%"); });
    L.push("", "TOP LETTERS");
    d.letters.slice(0, 15).forEach(function (r) { L.push("  " + ljust(r[0], 6) + rjust(r[1], 6) + "  " + r[2] + "%"); });
    L.push("", "PALINDROMES: " + (d.palindromes.length ? d.palindromes.join(", ") : "none"));
    L.push("KEYWORDS: " + (d.keywords.length ? d.keywords.map(function (k) { return k[0]; }).join(", ") : "none"));
    L.push("WATERINESS: " + d.wateriness.percent + "%", "", "Heuristic analysis; see README for limitations.");
    return L.join("\n") + "\n";
  }
  function q(v) { v = String(v); return /[",\n\r]/.test(v) ? '"' + v.replace(/"/g, '""') + '"' : v; }
  function toCsv(d) {
    var L = ["section,name,value,percent"];
    d.stats_table.forEach(function (r) { L.push(["stats", q(r[0]), q(r[1]), ""].join(",")); });
    d.words_frequency.forEach(function (r) { L.push(["word", q(r[0]), r[1], r[2]].join(",")); });
    d.letters.forEach(function (r) { L.push(["letter", q(r[0]), r[1], r[2]].join(",")); });
    d.bigrams.forEach(function (r) { L.push(["bigram", q(r[0]), r[1], ""].join(",")); });
    d.trigrams.forEach(function (r) { L.push(["trigram", q(r[0]), r[1], ""].join(",")); });
    return L.join("\n") + "\n";
  }

  window.__engine = { Analyzer: Analyzer, toText: toText, toCsv: toCsv };

  var real = window.fetch;
  function jres(o, s) { return Promise.resolve(new Response(JSON.stringify(o), { status: s || 200, headers: { "Content-Type": "application/json" } })); }
  window.fetch = function (url, opt) {
    if (String(url).indexOf("/api/") !== 0) return real.apply(this, arguments);
    try {
      if (url === "/api/upload") {
        return new Promise(function (resolve) {
          var buf = opt.body, txt;
          try { txt = new TextDecoder("utf-8", { fatal: true }).decode(buf); } catch (e) { txt = new TextDecoder("windows-1251").decode(buf); }
          if (txt.charCodeAt(0) === 0xFEFF) txt = txt.slice(1);
          resolve(new Response(JSON.stringify({ text: txt }), { status: 200, headers: { "Content-Type": "application/json" } }));
        });
      }
      var b = JSON.parse(opt.body || "{}");
      var a = new Analyzer(b.text || "", b.language || "auto");
      if (url === "/api/analyze") return jres(a.analyze());
      if (url === "/api/search") { a.validate(); return jres(a.search(b.word || "")); }
      if (url === "/api/export") {
        var d = a.analyze(), k = String(b.format || "txt").toLowerCase(), body, type;
        if (k === "json") { body = JSON.stringify(d, null, 2); type = "application/json"; }
        else if (k === "csv") { body = "﻿" + toCsv(d); type = "text/csv"; }
        else { body = toText(d); type = "text/plain"; }
        return Promise.resolve(new Response(new Blob([body], { type: type + ";charset=utf-8" }), { status: 200 }));
      }
      return jres({ error: "Not found." }, 404);
    } catch (e) { return jres({ error: e.isApp ? e.message : "Analysis failed: " + e.message }, 400); }
  };
})();

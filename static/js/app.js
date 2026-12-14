(function () {
  var state = { report: null, sort: "frequency", shown: 100 };
  var $ = function (id) { return document.getElementById(id); };
  var SAMPLE = "Technology changes the way we live. A man, a plan, a canal: Panama! The level of the radar is on the radar screen.\n\nSecond paragraph: the analyzer counts words, letters and sentences. The analyzer finds palindromes like civic, anna and noon, and the analyzer finds repeated phrases.";

  function esc(value) {
    return String(value).replace(/[&<>"']/g, function (c) {
      return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c];
    });
  }
  function setError(message) { $("error").textContent = message || ""; }
  function updateCounter() {
    var n = $("text").value.length;
    $("counter").textContent = n.toLocaleString("en-US") + " characters";
  }
  function post(url, payload) {
    return fetch(url, { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(payload) });
  }
  function readError(response) {
    return response.json().then(function (d) { return d.error || "Server error."; }).catch(function () { return "Server error."; });
  }
  function payload(extra) {
    var data = { text: $("text").value, language: $("language").value };
    for (var k in extra) data[k] = extra[k];
    return data;
  }

  function analyze() {
    setError("");
    if ($("text").value.trim() === "") { setError("The text is empty. Paste or upload some text first."); return; }
    $("analyzeBtn").disabled = true;
    $("analyzeBtn").textContent = "ANALYZING…";
    post("/api/analyze", payload({})).then(function (r) {
      if (!r.ok) return readError(r).then(function (m) { throw new Error(m); });
      return r.json();
    }).then(function (report) {
      state.report = report;
      render(report);
      $("results").hidden = false;
      location.hash = "#engine";
    }).catch(function (e) {
      setError(e.message === "Failed to fetch" ? "Cannot reach the server. Is it running?" : e.message);
    }).then(function () {
      $("analyzeBtn").disabled = false;
      $("analyzeBtn").textContent = "ANALYZE";
    });
  }

  function chips(id, rows, withCount) {
    var box = $(id);
    if (!rows.length) { box.innerHTML = '<span class="empty">none</span>'; return; }
    box.innerHTML = rows.map(function (r) {
      if (Array.isArray(r)) return '<span class="chip">' + esc(r[0]) + (withCount ? "<small>" + esc(r[1]) + "</small>" : "") + "</span>";
      return '<span class="chip">' + esc(r) + "</span>";
    }).join("");
  }
  function simpleTable(id, head, rows) {
    var html = "<tr>" + head.map(function (h) { return "<th>" + h + "</th>"; }).join("") + "</tr>";
    if (!rows.length) html += '<tr><td colspan="' + head.length + '">none</td></tr>';
    rows.forEach(function (r) { html += "<tr>" + r.map(function (c) { return "<td>" + esc(c) + "</td>"; }).join("") + "</tr>"; });
    $(id).innerHTML = html;
  }
  function barRows(id, rows, valueIndex, labelIndex, suffix) {
    var max = 0;
    rows.forEach(function (r) { if (r[valueIndex] > max) max = r[valueIndex]; });
    var html = "";
    rows.forEach(function (r) {
      var w = max ? Math.round(r[valueIndex] * 100 / max) : 0;
      html += '<div class="row"><span>' + esc(r[labelIndex]) + '</span><div class="track"><div class="fill" data-w="' + w + '"></div></div><span>' + esc(r[valueIndex]) + (suffix ? " · " + esc(r[2]) + "%" : "") + "</span></div>";
    });
    $(id).innerHTML = html;
    setTimeout(function () {
      $(id).querySelectorAll(".fill").forEach(function (f) { f.style.width = f.getAttribute("data-w") + "%"; });
    }, 30);
  }

  function renderWords() {
    var key = { frequency: "words_frequency", rare: "words_rare", alphabet: "words_alphabet", length: "words_length" }[state.sort];
    var min = parseInt($("minCount").value, 10);
    if (isNaN(min) || min < 1) min = 1;
    var rows = state.report[key].filter(function (r) { return r[1] >= min; });
    var max = state.report.words_frequency.length ? state.report.words_frequency[0][1] : 1;
    var html = "<tr><th>#</th><th>Word</th><th>Count</th><th>Share</th></tr>";
    rows.slice(0, state.shown).forEach(function (r, i) {
      var w = Math.max(2, Math.round(r[1] * 60 / max));
      html += "<tr><td>" + (i + 1) + "</td><td>" + esc(r[0]) + "</td><td>" + r[1] + '</td><td><span class="pbar" style="width:' + w + 'px"></span>' + r[2] + "%</td></tr>";
    });
    if (!rows.length) html += '<tr><td colspan="4">No words match the filter.</td></tr>';
    $("wordTable").innerHTML = html;
    $("moreBtn").hidden = rows.length <= state.shown;
  }

  function render(d) {
    $("langNote").textContent = "Detected / selected language: " + d.language_name;
    $("kpis").innerHTML = d.stats_table.map(function (r, i) {
      return '<div class="kpi" style="animation-delay:' + (i * 30) + 'ms"><b>' + esc(r[1]) + "</b><span>" + esc(r[0]) + "</span></div>";
    }).join("");
    state.sort = "frequency";
    state.shown = 100;
    document.querySelectorAll("#sortTabs button").forEach(function (b) { b.classList.toggle("on", b.dataset.sort === "frequency"); });
    renderWords();
    $("searchResult").textContent = "";
    var vs = d.vowel_split;
    $("vowelBar").innerHTML = '<div class="v" style="width:' + vs.vowels_percent + '%">vowels ' + vs.vowels_percent + '%</div><div class="c" style="width:' + vs.consonants_percent + '%">consonants ' + vs.consonants_percent + "%</div>";
    barRows("letterChart", d.letters, 1, 0, true);
    chips("longestWords", d.longest_words, true);
    chips("shortestWords", d.shortest_words, true);
    chips("onceWords", d.unique_once.slice(0, 80), false);
    chips("repeatedWords", d.repeated.slice(0, 60), true);
    var s = d.sentences;
    var info = '<div class="kv"><span>Sentences</span><b>' + s.count + "</b><span>Avg words / sentence</span><b>" + s.average_words + "</b></div>";
    info += '<div class="quote"><b>Longest (' + s.longest_words + " words):</b> " + esc(s.longest) + "</div>";
    info += '<div class="quote"><b>Shortest (' + s.shortest_words + " words):</b> " + esc(s.shortest) + "</div>";
    $("sentenceInfo").innerHTML = info;
    barRows("sentenceChart", s.distribution.map(function (r) { return [r[0], r[1]]; }), 1, 0, false);
    var ld = d.length_distribution, lmax = 0;
    ld.forEach(function (r) { if (r[1] > lmax) lmax = r[1]; });
    $("lengthChart").innerHTML = ld.map(function (r) {
      return '<div class="vcol"><span>' + r[1] + '</span><div class="vfill" data-h="' + (lmax ? Math.round(r[1] * 170 / lmax) : 0) + '"></div><span>' + esc(r[0]) + "</span></div>";
    }).join("");
    setTimeout(function () {
      $("lengthChart").querySelectorAll(".vfill").forEach(function (f) { f.style.height = f.getAttribute("data-h") + "px"; });
    }, 30);
    chips("palindromes", d.palindromes, false);
    var wa = d.wateriness;
    $("gauge").innerHTML = "<div></div>";
    setTimeout(function () { $("gauge").firstChild.style.width = Math.min(100, wa.percent) + "%"; }, 30);
    $("gaugeText").textContent = wa.percent + "% — " + wa.stop_words_total + " stop-word occurrences (" + wa.stop_words_unique + " unique). Formula: " + wa.formula + ".";
    chips("keywords", d.keywords, true);
    simpleTable("bigrams", ["Pair", "Count"], d.bigrams);
    simpleTable("trigrams", ["Triple", "Count"], d.trigrams);
    chips("stopWords", wa.list, true);
    simpleTable("paragraphTable", ["#", "Words", "Preview"], d.paragraphs.rows);
    var text = d.stats_table.map(function (r) { return r[0].padEnd(34) + r[1]; }).join("\n");
    $("summary").textContent = "TEXT ANALYZER REPORT\nLanguage: " + d.language_name + "\n\n" + text + "\n\nPalindromes: " + (d.palindromes.join(", ") || "none") + "\nWateriness: " + wa.percent + "%";
  }

  function search() {
    var word = $("searchInput").value;
    if (!state.report) return;
    post("/api/search", payload({ word: word })).then(function (r) {
      if (!r.ok) return readError(r).then(function (m) { throw new Error(m); });
      return r.json();
    }).then(function (res) {
      $("searchResult").textContent = res.found
        ? "'" + res.word + "': " + res.count + " times, " + res.percent + "% of all words, rank #" + res.rank
        : "'" + res.word + "' was not found.";
    }).catch(function (e) { $("searchResult").textContent = e.message; });
  }

  function exportReport(kind) {
    setError("");
    post("/api/export", payload({ format: kind })).then(function (r) {
      if (!r.ok) return readError(r).then(function (m) { throw new Error(m); });
      return r.blob();
    }).then(function (blob) {
      var url = URL.createObjectURL(blob);
      var a = document.createElement("a");
      a.href = url;
      a.download = "text_analyzer_report." + kind;
      document.body.appendChild(a);
      a.click();
      a.remove();
      setTimeout(function () { URL.revokeObjectURL(url); }, 1000);
    }).catch(function (e) { setError(e.message); });
  }

  function upload(file) {
    setError("");
    if (!file) return;
    if (!/\.txt$/i.test(file.name)) { setError("Only .txt files are supported."); return; }
    file.arrayBuffer().then(function (buffer) {
      return fetch("/api/upload", { method: "POST", body: buffer });
    }).then(function (r) {
      if (!r.ok) return readError(r).then(function (m) { throw new Error(m); });
      return r.json();
    }).then(function (res) {
      $("text").value = res.text;
      updateCounter();
    }).catch(function (e) { setError(e.message); });
    $("fileInput").value = "";
  }

  $("text").addEventListener("input", updateCounter);
  $("analyzeBtn").addEventListener("click", analyze);
  $("clearBtn").addEventListener("click", function () {
    $("text").value = ""; updateCounter(); setError(""); $("results").hidden = true; state.report = null;
  });
  $("pasteBtn").addEventListener("click", function () {
    if (!navigator.clipboard || !navigator.clipboard.readText) { setError("Clipboard access is not available. Use Ctrl+V."); return; }
    navigator.clipboard.readText().then(function (t) { $("text").value = t; updateCounter(); setError(""); })
      .catch(function () { setError("Clipboard access was denied. Use Ctrl+V."); });
  });
  $("sampleBtn").addEventListener("click", function () { $("text").value = SAMPLE; updateCounter(); setError(""); });
  $("fileInput").addEventListener("change", function (e) { upload(e.target.files[0]); });
  $("sortTabs").addEventListener("click", function (e) {
    var b = e.target.closest("button");
    if (!b || !state.report) return;
    state.sort = b.dataset.sort;
    state.shown = 100;
    document.querySelectorAll("#sortTabs button").forEach(function (x) { x.classList.toggle("on", x === b); });
    renderWords();
  });
  $("minCount").addEventListener("input", function () { state.shown = 100; if (state.report) renderWords(); });
  $("moreBtn").addEventListener("click", function () { state.shown += 200; renderWords(); });
  $("searchBtn").addEventListener("click", search);
  $("searchInput").addEventListener("keydown", function (e) { if (e.key === "Enter") search(); });
  document.querySelectorAll("[data-export]").forEach(function (b) {
    b.addEventListener("click", function () { exportReport(b.dataset.export); });
  });
  $("themeBtn").addEventListener("click", function () {
    var root = document.documentElement;
    var next = root.getAttribute("data-theme") === "dark" ? "light" : "dark";
    root.setAttribute("data-theme", next);
    try { localStorage.setItem("ta-theme", next); } catch (e) {}
  });
  try {
    var saved = localStorage.getItem("ta-theme");
    if (saved) document.documentElement.setAttribute("data-theme", saved);
  } catch (e) {}
  updateCounter();
})();

/* Site config + the hero "messy -> clean" demo. No dependencies. */

/* ---- Edit links here. Every [data-link] anchor on every page reads from this. ---- */
const LINKS = {
  upwork: "https://www.upwork.com/freelancers/~01c7de034bef5d603e",
  freelancer: "https://www.freelancer.com/u/Sisirkausthubh99",
  github: "https://github.com/captof-omuamua",
  fiverr: "https://www.fiverr.com/sisir" // verify URL
};
document.querySelectorAll("[data-link]").forEach(a => {
  const url = LINKS[a.dataset.link];
  if (url) { a.href = url; a.target = "_blank"; a.rel = "noopener"; }
  const u = a.querySelector(".u");
  if (u && url) u.textContent = url.replace(/^https:\/\/(www\.)?/, "");
});

/* ---- Messy -> clean demo ---- */
(function () {
  const root = document.getElementById("demo");
  if (!root) return;

  const COLS = ["ID", "Date", "Category", "Customer", "Amount"];
  const KEYS = ["id", "date", "category", "customer", "amount"];
  const RAW = [
    [" 1001", "12-Mar-2024", "Electronics", "Verma Traders ", "1,200"],
    ["1002", "25/03/24", "Furniture", "Iyer  Traders", "850"],
    ["1003", "03/04/24", "Electroncs", "Joshi Enterprises", "Rs. 2,450"],
    ["1004", "March 9, 2024", "Software", "Banerjee Ent", "N/A"],
    ["1005", "2024-03-11", "furniture", "Reddy Traders", "1,750"],
    ["1002", "25/03/24", "Furniture ", "Iyer Traders", "850"],
    ["1006", "14.03.2024", "Electronics", "Sharma Traders", "640"],
    ["1007", "31/04/2024", "Software", "Nair Traders", "1,100"]
  ];
  const MONTHS = ["jan","feb","mar","apr","may","jun","jul","aug","sep","oct","nov","dec"];
  const pad = n => String(n).padStart(2, "0");
  const iso = (y, m, d) => {
    if (y < 100) y += 2000;
    const dt = new Date(Date.UTC(y, m - 1, d));
    if (dt.getUTCFullYear() !== y || dt.getUTCMonth() !== m - 1 || dt.getUTCDate() !== d) return null;
    return y + "-" + pad(m) + "-" + pad(d);
  };

  function lev(a, b) {
    const dp = Array.from({ length: a.length + 1 }, (_, i) => [i, ...Array(b.length).fill(0)]);
    for (let j = 1; j <= b.length; j++) dp[0][j] = j;
    for (let i = 1; i <= a.length; i++) for (let j = 1; j <= b.length; j++)
      dp[i][j] = Math.min(dp[i-1][j] + 1, dp[i][j-1] + 1, dp[i-1][j-1] + (a[i-1] === b[j-1] ? 0 : 1));
    return dp[a.length][b.length];
  }

  /* Day/month order is inferred from evidence elsewhere in the column, never guessed. */
  function slashOrder() {
    for (const r of RAW) {
      const m = r[1].trim().match(/^(\d{1,2})[\/.](\d{1,2})[\/.](\d{2,4})$/);
      if (m && +m[1] > 12) return { order: "dmy", from: r[1].trim() };
      if (m && +m[2] > 12) return { order: "mdy", from: r[1].trim() };
    }
    return null;
  }

  function canonicalCategories() {
    const count = {};
    RAW.forEach(r => { const k = r[2].trim().replace(/\s+/g, " "); const t = k.charAt(0).toUpperCase() + k.slice(1).toLowerCase(); count[t] = (count[t] || 0) + 1; });
    return count;
  }

  /* Build the list of fixes by actually running the rules over the raw rows. */
  function plan() {
    const steps = [], clean = [];
    const ev = slashOrder();
    const cats = canonicalCategories();
    const dominant = Object.keys(cats).filter(k => cats[k] >= 2);
    RAW.forEach((row, r) => {
      const out = [];
      row.forEach((raw, c) => {
        const key = KEYS[c];
        const trimmed = raw.trim().replace(/\s+/g, " ");
        const stray = trimmed !== raw;
        let to = trimmed, kind = null, rule = null, why = null;
        if (key === "date") {
          let m, res = null, note = null;
          if ((m = trimmed.match(/^(\d{4})-(\d{2})-(\d{2})$/))) { res = iso(+m[1], +m[2], +m[3]); if (!stray) { out.push(trimmed); return; } }
          else if ((m = trimmed.match(/^(\d{1,2})-([A-Za-z]{3})[a-z]*-(\d{4})$/))) { res = iso(+m[3], MONTHS.indexOf(m[2].toLowerCase()) + 1, +m[1]); note = "month name"; }
          else if ((m = trimmed.match(/^([A-Za-z]{3})[a-z]* (\d{1,2}), (\d{4})$/))) { res = iso(+m[3], MONTHS.indexOf(m[1].toLowerCase()) + 1, +m[2]); note = "month name"; }
          else if ((m = trimmed.match(/^(\d{1,2})\.(\d{1,2})\.(\d{4})$/))) { res = iso(+m[3], +m[2], +m[1]); note = "dots to ISO"; }
          else if ((m = trimmed.match(/^(\d{1,2})\/(\d{1,2})\/(\d{2,4})$/))) {
            if (!ev) { kind = "flag"; why = "can't tell dd/mm from mm/dd"; }
            else {
              const dmy = ev.order === "dmy";
              res = dmy ? iso(+m[3], +m[2], +m[1]) : iso(+m[3], +m[1], +m[2]);
              note = (dmy ? "dd/mm" : "mm/dd") + ", from " + ev.from;
              if (!res) { kind = "flag"; why = "that date doesn't exist"; }
            }
          } else { kind = "flag"; why = "unknown date format"; }
          if (!kind && res) { to = res; kind = "fix"; rule = "date"; why = note; }
        } else if (key === "category") {
          const norm = trimmed.charAt(0).toUpperCase() + trimmed.slice(1).toLowerCase();
          if (cats[norm] >= 2 || dominant.includes(norm)) { if (norm !== raw) { to = norm; kind = "fix"; rule = "category"; why = norm.toLowerCase() === trimmed.toLowerCase() && trimmed !== norm ? "casing" : "stray space"; } }
          else {
            const near = dominant.filter(d => lev(d.toLowerCase(), norm.toLowerCase()) <= 2);
            if (near.length === 1 && cats[norm] === 1) { to = near[0]; kind = "fix"; rule = "category"; why = "spelling variant, rare vs " + cats[near[0]] + " correct"; }
          }
        } else if (key === "amount") {
          if (/^(n\/?a|null|-|tbd)?$/i.test(trimmed)) { to = ""; kind = "flag"; rule = "amount"; why = "missing, left blank for you"; }
          else {
            const m = trimmed.match(/^(rs\.?|inr|\$)?\s*(\d{1,3}(?:,\d{3})*|\d+)$/i);
            if (m && (m[1] || /,/.test(trimmed) || stray)) {
              to = String(+m[2].replace(/,/g, "")); kind = "fix"; rule = "amount";
              why = m[1] ? "currency prefix, text to number" : /,/.test(trimmed) ? "text to number" : "stray space";
            }
          }
        } else if (stray) {
          kind = "fix"; rule = key; why = /\s{2,}/.test(raw.trim()) ? "double space" : "stray space";
        }
        if (kind) steps.push({ r, c, from: raw, to, kind, rule: rule || key, why });
        out.push(kind === "flag" && key !== "amount" ? raw : to);
      });
      // row-level check: identical to an earlier row after cleaning?
      const dup = clean.findIndex(p => p.join("|") === out.join("|"));
      if (dup >= 0) steps.push({ r, c: -1, kind: "remove", why: "duplicate of row " + (dup + 2), from: "", to: "" });
      clean.push(out);
    });
    return steps;
  }

  /* ---- DOM ---- */
  const table = root.querySelector("table");
  const logEl = root.querySelector(".log");
  const goBtn = root.querySelector(".go");
  const resetBtn = root.querySelector(".reset");
  const tally = root.querySelector(".tally");
  const live = root.querySelector(".sr-live");
  const reduce = window.matchMedia("(prefers-reduced-motion: reduce)");
  let timer = null, cells = [], rowEls = [];

  const el = (tag, cls, text) => { const e = document.createElement(tag); if (cls) e.className = cls; if (text !== undefined) e.textContent = text; return e; };

  function showRaw(td, text) {
    td.textContent = "";
    const re = /^ +| +$| {2,}/g; let last = 0, m;
    while ((m = re.exec(text))) {
      if (m.index > last) td.append(text.slice(last, m.index));
      td.append(el("i", "ws", m[0])); last = m.index + m[0].length;
    }
    td.append(text.slice(last));
  }

  function build() {
    table.innerHTML = "";
    const cap = el("caption", null, "orders_raw.csv, 8 rows. Stray spaces are tinted.");
    cap.className = "sr";
    const thead = el("thead"), hr = el("tr");
    hr.append(el("th", "rn", "1"));
    COLS.forEach((n, i) => { const th = el("th", ["c-id","c-date","c-cat","","c-amt"][i], n); th.scope = "col"; hr.append(th); });
    thead.append(hr);
    const tb = el("tbody");
    cells = []; rowEls = [];
    RAW.forEach((row, r) => {
      const tr = el("tr"); const th = el("th", "rn", String(r + 2)); th.scope = "row"; tr.append(th);
      cells[r] = [];
      row.forEach((v, c) => {
        const td = el("td"); showRaw(td, v);
        if (KEYS[c] === "amount") td.classList.add("txt");
        tr.append(td); cells[r][c] = td;
      });
      rowEls.push(tr); tb.append(tr);
    });
    table.append(cap, thead, tb);
    logEl.innerHTML = ""; logEl.append(el("li", "idle", "Nothing changed yet. Press “Clean it”."));
    tally.innerHTML = "";
    tally.append(el("span", null, "8 rows · 5 columns · untouched"));
  }

  function logLine(s) {
    const first = logEl.querySelector(".idle"); if (first) first.remove();
    const li = el("li");
    if (s.kind === "remove") {
      li.append(el("span", "where", "row " + (s.r + 2) + " · duplicate"), el("span", "to", s.why), el("span", "tag", "removed"));
    } else if (s.kind === "flag") {
      li.append(el("span", "where", "row " + (s.r + 2) + " · " + KEYS[s.c]), el("span", "from", s.from.trim() || "(empty)"), el("span", "why", s.why), el("span", "tag fl", "flagged"));
    } else {
      li.append(el("span", "where", "row " + (s.r + 2) + " · " + KEYS[s.c]), el("span", "from", s.from.replace(/ /g, "·")), el("span", null, "→"), el("span", "to", s.to), s.why ? el("span", "why", "(" + s.why + ")") : "");
    }
    logEl.append(li); logEl.scrollTop = logEl.scrollHeight;
  }

  function apply(s, final) {
    if (s.kind === "remove") { rowEls[s.r].classList.add("gone"); return; }
    const td = cells[s.r][s.c];
    td.classList.remove("now");
    if (s.kind === "flag") {
      td.classList.add("flag");
      if (s.to === "" && KEYS[s.c] === "amount") { td.textContent = "(blank)"; td.classList.add("empty"); }
      else td.textContent = s.from.trim();
    } else {
      td.textContent = s.to; td.classList.add("fixed");
      if (KEYS[s.c] === "amount") td.classList.add("num");
    }
  }

  function summary(steps) {
    const f = steps.filter(s => s.kind === "fix").length, fl = steps.filter(s => s.kind === "flag").length, rm = steps.filter(s => s.kind === "remove").length;
    tally.innerHTML = "";
    [["fixed", f], ["flagged for you", fl], ["removed", rm]].forEach(([k, n]) => { const sp = el("span"); sp.append(el("b", null, String(n)), " " + k); tally.append(sp); });
    live.textContent = "Done. " + f + " cells fixed, " + fl + " flagged for review, " + rm + " duplicate row removed.";
    rowEls.forEach((tr, r) => { const td = cells[r][4]; if (!tr.classList.contains("gone") && !td.classList.contains("flag")) td.classList.add("num"); });
    // everything fixed settles to the "ok" colour
    root.querySelectorAll("td.fixed").forEach(td => { td.classList.remove("fixed"); td.classList.add("settled"); });
  }

  function run() {
    goBtn.disabled = true; resetBtn.disabled = false;
    const steps = plan(); let i = 0;
    const fast = reduce.matches;
    const next = () => {
      if (i >= steps.length) { summary(steps); return; }
      const s = steps[i++];
      if (fast) { apply(s); logLine(s); next(); return; }
      if (s.kind !== "remove") cells[s.r][s.c].classList.add("now");
      else rowEls[s.r].querySelectorAll("td").forEach(t => t.classList.add("now"));
      timer = setTimeout(() => {
        rowEls[s.r].querySelectorAll("td.now").forEach(t => t.classList.remove("now"));
        apply(s); logLine(s);
        timer = setTimeout(next, 150);
      }, 200);
    };
    next();
  }

  goBtn.addEventListener("click", run);
  resetBtn.addEventListener("click", () => { clearTimeout(timer); build(); live.textContent = ""; goBtn.disabled = false; resetBtn.disabled = true; goBtn.focus(); });
  build(); resetBtn.disabled = true;
  if (/[?&]autorun/.test(location.search)) run(); // QA hook for screenshots
})();

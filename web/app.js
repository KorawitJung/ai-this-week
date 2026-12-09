// AI สัปดาห์นี้: renders one week from data/weeks/<sunday>.json. All text goes in with textContent.
(() => {
  "use strict";
  const CATS = ["Business", "Models & Research", "Policy & Society", "Products",
                "Health & Science", "Chips & Hardware", "Thailand", "General"];
  const $ = (s) => document.querySelector(s);
  const params = new URLSearchParams(location.search);
  const state = {
    lang: params.get("lang") || localStorage.getItem("aitw-lang") || "th",
    week: params.get("week"), index: null, data: null,
  };
  if (!["th", "en"].includes(state.lang)) state.lang = "th";
  const t = (k) => window.I18N[state.lang][k];
  const pick = (obj, base) => obj[`${base}_${state.lang}`] || obj[`${base}_th`] || "";

  function el(tag, attrs = {}, ...kids) {
    const n = document.createElement(tag);
    for (const [k, v] of Object.entries(attrs)) {
      if (v == null || v === false) continue;
      if (k === "class") n.className = v;
      else if (k === "text") n.textContent = v;
      else if (k.startsWith("on")) n.addEventListener(k.slice(2), v);
      else n.setAttribute(k, v === true ? "" : v);
    }
    for (const kid of kids.flat()) if (kid != null) n.append(kid.nodeType ? kid : document.createTextNode(kid));
    return n;
  }
  const svg = (tag, attrs = {}) => {
    const n = document.createElementNS("http://www.w3.org/2000/svg", tag);
    for (const [k, v] of Object.entries(attrs)) n.setAttribute(k, v);
    return n;
  };
  const fmtDate = (iso, opts) => new Date(`${iso}T12:00:00+07:00`).toLocaleDateString(
    state.lang === "th" ? "th-TH" : "en-GB", { timeZone: "Asia/Bangkok", ...opts });
  const fmtNum = (n) => n.toLocaleString(state.lang === "th" ? "th-TH" : "en-US");
  const host = (url) => { try { return new URL(url).hostname.replace(/^www\./, ""); } catch { return ""; } };

  // ------------------------------------------------------------------ tooltip
  const tip = $("#tip");
  function showTip(target, lines) {
    tip.replaceChildren(...lines.map((l, i) => el(i ? "span" : "strong", { text: l })));
    tip.hidden = false;
    const r = target.getBoundingClientRect(), w = tip.offsetWidth, h = tip.offsetHeight;
    let x = r.left + r.width / 2 - w / 2, y = r.top - h - 10;
    x = Math.max(8, Math.min(x, innerWidth - w - 8));
    if (y < 8) y = r.bottom + 10;
    tip.style.transform = `translate(${Math.round(x)}px, ${Math.round(y + scrollY)}px)`;
  }
  const hideTip = () => { tip.hidden = true; };
  function hoverable(node, lines) {
    node.setAttribute("tabindex", "0");
    node.addEventListener("pointerenter", () => showTip(node, lines()));
    node.addEventListener("pointerleave", hideTip);
    node.addEventListener("focus", () => showTip(node, lines()));
    node.addEventListener("blur", hideTip);
  }
  addEventListener("scroll", hideTip, { passive: true });

  // ------------------------------------------------------------------ static text
  function applyText() {
    document.documentElement.lang = state.lang;
    document.querySelectorAll("[data-i18n]").forEach((n) => { n.textContent = t(n.dataset.i18n); });
    document.querySelectorAll(".lang button").forEach((b) => b.setAttribute("aria-pressed", String(b.dataset.lang === state.lang)));
    document.title = state.lang === "th" ? "AI สัปดาห์นี้ · 5 เรื่อง AI ที่ควรรู้ แบบเข้าใจง่าย"
                                         : "AI This Week · 5 AI stories worth knowing, in plain language";
  }

  function fillWeeks() {
    const sel = $("#week");
    sel.replaceChildren(...state.index.weeks.map((w) => el("option", {
      value: w.week_start, selected: w.week_start === state.week,
      text: `${fmtDate(w.week_start, { day: "numeric", month: "short" })} – ${fmtDate(w.week_end, { day: "numeric", month: "short", year: "numeric" })}${w.complete ? "" : ` · ${t("weekLive")}`}`,
    })));
  }

  // ------------------------------------------------------------------ hero
  function renderHero(d) {
    const top = d.top5;
    $("#range").textContent = t("weekOf")(fmtDate(d.week_start, { day: "numeric", month: "long" }),
                                          fmtDate(d.week_end, { day: "numeric", month: "long", year: "numeric" }));
    const status = $("#status");
    status.hidden = false;
    status.textContent = d.complete ? t("weekDone") : t("weekLive");
    status.classList.toggle("pill--live", !d.complete);
    $("#cover").textContent = top ? pick(top, "cover") : t("pendingCover");
    $("#intro").textContent = top ? pick(top, "intro") : t("pending");

    const delta = d.total_last ? Math.round((d.total - d.total_last) / d.total_last * 100) : null;
    const stats = [
      [fmtNum(d.total), t("statHeadlines"), d.complete && delta != null ? t("vsLast")(delta) : null],
      [fmtNum(d.sources), t("statSources"), null],
      [fmtNum(d.thai_trends.ai_touched.length), t("statTrends"), null],
    ];
    $("#stats").replaceChildren(...stats.map(([v, label, note]) =>
      el("div", { class: "stat" }, el("dt", { text: label }), el("dd", {}, el("span", { class: "stat__v", text: v }),
        note ? el("span", { class: "stat__note", text: note }) : null))));
  }

  function renderLive() {
    const box = $("#live"), cur = state.index.current_week;
    const w = state.index.weeks.find((x) => x.week_start === cur);
    if (!cur || cur === state.week || !w) { box.hidden = true; return; }
    fetch(`data/weeks/${cur}.json`).then((r) => r.json()).then((d) => {
      const who = d.players[0] ? d.players[0].name : "";
      const link = el("a", { href: `?week=${cur}&lang=${state.lang}`, text: t("liveLink"), onclick: (e) => { e.preventDefault(); go(cur); } });
      const parts = t("liveStrip")(fmtNum(d.total), who, "\u0000").split("\u0000");
      box.replaceChildren(el("span", { class: "live__dot", "aria-hidden": "true" }), parts[0], link, parts[1] || "");
      box.hidden = false;
    }).catch(() => { box.hidden = true; });
  }

  // ------------------------------------------------------------------ top 5
  function renderTop5(d) {
    const list = $("#top5-list");
    if (!d.top5) {
      list.replaceChildren(el("li", { class: "top5__pending" }, el("p", { text: t("pending") })));
      return;
    }
    list.replaceChildren(...d.top5.items.map((it, i) => {
      const links = it.links.map((u) => {
        const h = [...d.briefed, ...d.top_stories].find((x) => x.url === u);
        return el("a", { href: u, target: "_blank", rel: "noopener", class: "src" },
          `${t("readMore")} · ${h ? h.source : host(u)}`);
      });
      return el("li", { class: "story" },
        el("div", { class: "story__num", "aria-hidden": "true", text: String(i + 1).padStart(2, "0") }),
        el("div", { class: "story__body" },
          el("h3", { class: "story__title", text: pick(it, "title") }),
          el("div", { class: "story__cols" },
            el("div", {}, el("p", { class: "label", text: t("whatHappened") }), el("p", { text: pick(it, "what") })),
            el("div", { class: "story__why" }, el("p", { class: "label", text: t("whyCare") }), el("p", { text: pick(it, "why") }))),
          it.term ? el("p", { class: "term" }, el("span", { class: "term__k", text: `${t("term")}: ${it.term.word}` }),
                                               el("span", { text: it.term[state.lang] || it.term.th })) : null,
          it.money ? el("p", { class: "warn", role: "note" }, el("span", { class: "warn__icon", "aria-hidden": "true", text: "!" }), t("money")) : null,
          el("p", { class: "story__links" }, links)));
    }));
  }

  // ------------------------------------------------------------------ players (single-series bars + last-week tick)
  function renderPlayers(d) {
    const box = $("#players");
    const rows = d.players.slice(0, 8);
    const max = Math.max(1, ...rows.map((p) => Math.max(p.this, p.last)));
    box.replaceChildren(...rows.map((p) => {
      const bar = el("div", { class: "bar__track" },
        el("div", { class: "bar__fill", style: `width:${(p.this / max) * 100}%` }),
        p.last ? el("div", { class: "bar__tick", style: `left:${(p.last / max) * 100}%`, title: t("lastWeekTick") }) : null);
      const row = el("div", { class: "bar", "aria-label": `${p.name}: ${p.this} ${t("headlines")}, ${t("lastWeekTick")} ${p.last}` },
        el("span", { class: "bar__name", text: p.name }), bar,
        el("span", { class: "bar__val" }, el("b", { text: fmtNum(p.this) }),
          el("span", { class: "bar__delta", text: p.this === p.last ? "" : `${p.this > p.last ? "▲" : "▼"} ${Math.abs(p.this - p.last)}` })));
      hoverable(row, () => [p.name, `${p.this} ${t("headlines")} · ${t("lastWeekTick")} ${p.last}`,
                            p.top.title_th && state.lang === "th" ? p.top.title_th : p.top.title]);
      row.addEventListener("click", () => window.open(p.top.url, "_blank", "noopener"));
      return row;
    }));
    box.append(el("p", { class: "bars__key" }, el("span", { class: "key-fill" }), t("headlines"),
                  el("span", { class: "key-tick" }), t("lastWeekTick")));
  }

  // ------------------------------------------------------------------ stacked bars per day
  function renderDays(d) {
    const W = 720, H = 300, pad = { l: 34, r: 8, t: 22, b: 30 }, GAP = 2;
    const iw = W - pad.l - pad.r, ih = H - pad.t - pad.b;
    const max = Math.max(1, ...d.by_day.map((x) => x.total));
    const step = Math.pow(10, Math.floor(Math.log10(max))) * (max / Math.pow(10, Math.floor(Math.log10(max))) > 5 ? 2 : 1);
    const top = Math.ceil(max / step) * step;
    const y = (v) => pad.t + ih - (v / top) * ih;
    const col = iw / 7, bw = Math.min(56, col * 0.62);

    const s = svg("svg", { viewBox: `0 0 ${W} ${H}`, role: "img", "aria-label": t("days"), class: "stack__svg" });
    for (let v = 0; v <= top; v += step) {
      s.append(svg("line", { x1: pad.l, x2: W - pad.r, y1: y(v), y2: y(v), class: v ? "grid" : "axis" }));
      const tx = svg("text", { x: pad.l - 6, y: y(v) + 4, class: "tick", "text-anchor": "end" }); tx.textContent = v; s.append(tx);
    }
    d.by_day.forEach((day, i) => {
      const x = pad.l + col * i + (col - bw) / 2;
      let acc = 0;
      const segs = CATS.filter((c) => day.counts[c] > 0);
      segs.forEach((c, j) => {
        const v = day.counts[c], y0 = y(acc), y1 = y(acc + v), last = j === segs.length - 1;
        const h = Math.max(0, y0 - y1 - (j ? GAP : 0));
        const g = svg("g", { class: "seg" });
        const r = svg("rect", { x, y: y1, width: bw, height: Math.max(h, 0.5), rx: last ? 4 : 0, fill: `var(--c${CATS.indexOf(c) + 1})` });
        if (last && h > 4) g.append(svg("rect", { x, y: y1 + 4, width: bw, height: h - 4, fill: `var(--c${CATS.indexOf(c) + 1})` }));
        g.prepend(r);
        // generous hit area for small segments
        g.append(svg("rect", { x: x - 6, y: y1 - 2, width: bw + 12, height: Math.max(h + 4, 8), fill: "transparent" }));
        s.append(g);
        hoverable(g, () => [t("cats")[c], `${v} ${t("headlines")} · ${fmtDate(day.date, { weekday: "short", day: "numeric", month: "short" })}`]);
        acc += v;
      });
      if (day.total) {
        const lab = svg("text", { x: x + bw / 2, y: y(day.total) - 6, class: "total", "text-anchor": "middle" });
        lab.textContent = day.total; s.append(lab);
      }
      const dl = svg("text", { x: x + bw / 2, y: H - 10, class: "tick", "text-anchor": "middle" });
      dl.textContent = fmtDate(day.date, { weekday: "short", day: "numeric" }); s.append(dl);
    });
    $("#days").replaceChildren(s);

    $("#legend").replaceChildren(...CATS.map((c, i) =>
      el("span", { class: "legend__item" }, el("span", { class: "sw", style: `background:var(--c${i + 1})` }), t("cats")[c])));

    const table = el("table", {},
      el("thead", {}, el("tr", {}, el("th", { text: t("day") }), CATS.map((c) => el("th", { text: t("cats")[c] })), el("th", { text: t("total") }))),
      el("tbody", {}, d.by_day.map((day) => el("tr", {},
        el("th", { text: fmtDate(day.date, { weekday: "short", day: "numeric", month: "short" }) }),
        CATS.map((c) => el("td", { text: day.counts[c] })), el("td", { text: day.total })))));
    $("#days-table").replaceChildren(table);
  }

  // ------------------------------------------------------------------ rising words, trends, covered
  function renderRising(d) {
    const ul = $("#rising");
    if (!d.rising_words.length) { ul.replaceChildren(el("li", { class: "empty", text: t("noRising") })); return; }
    ul.replaceChildren(...d.rising_words.map((w) => el("li", { class: "chip" },
      el("span", { class: "chip__w", text: w.word }),
      el("span", { class: "chip__n", text: `${w.last} → ${w.this}` }))));
  }

  function renderTrends(d) {
    const tt = d.thai_trends, box = $("#trends");
    const note = el("p", { class: "muted small", text: t("trendsCount")(fmtNum(tt.searches), tt.days_with_data) });
    if (!tt.ai_touched.length) { box.replaceChildren(el("p", { class: "empty", text: t("noTrends") }), note); return; }
    box.replaceChildren(el("ul", { class: "trend-list" }, tt.ai_touched.slice(0, 6).map((x) => el("li", {},
      el("div", { class: "trend__top" }, el("span", { class: "trend__term", text: x.term }),
         el("span", { class: "trend__n", text: `${fmtNum(x.traffic)}${t("searches")}` })),
      x.news_url ? el("a", { href: x.news_url, target: "_blank", rel: "noopener", class: "trend__news", text: x.news_title })
                 : el("span", { class: "trend__news", text: x.news_title }),
      el("span", { class: "muted small", text: fmtDate(x.date, { weekday: "short", day: "numeric", month: "short" }) })))), note);
  }

  function renderCovered(d) {
    $("#covered").replaceChildren(...d.top_stories.slice(0, 8).map((h) => el("li", {},
      el("a", { href: h.url, target: "_blank", rel: "noopener", text: state.lang === "th" && h.title_th ? h.title_th : h.title }),
      el("span", { class: "meta" }, `${h.source} · ${t("cats")[h.category] || h.category} · ${t("outlets")(h.coverage)}`))));
  }

  // ------------------------------------------------------------------ flow
  function render() {
    const d = state.data;
    applyText(); fillWeeks();
    renderHero(d); renderTop5(d); renderPlayers(d); renderDays(d); renderRising(d); renderTrends(d); renderCovered(d);
    renderLive();
    const tb = $("#table-toggle");
    tb.textContent = $("#days-table").hidden ? t("showTable") : t("hideTable");
  }

  async function go(week, push = true) {
    state.week = week;
    try {
      const r = await fetch(`data/weeks/${week}.json`);
      if (!r.ok) throw new Error(r.status);
      state.data = await r.json();
    } catch {
      $("#cover").textContent = t("loadError"); return;
    }
    if (push) {
      const u = new URL(location.href); u.searchParams.set("week", week);
      history.replaceState(null, "", u);
    }
    render();
  }

  document.querySelectorAll(".lang button").forEach((b) => b.addEventListener("click", () => {
    state.lang = b.dataset.lang; localStorage.setItem("aitw-lang", state.lang);
    const u = new URL(location.href); u.searchParams.set("lang", state.lang); history.replaceState(null, "", u);
    if (state.data) render();
  }));
  $("#week").addEventListener("change", (e) => go(e.target.value));
  $("#table-toggle").addEventListener("click", (e) => {
    const tbl = $("#days-table"); tbl.hidden = !tbl.hidden;
    e.currentTarget.setAttribute("aria-expanded", String(!tbl.hidden));
    e.currentTarget.textContent = tbl.hidden ? t("showTable") : t("hideTable");
  });

  applyText();
  fetch("data/index.json").then((r) => r.json()).then((idx) => {
    state.index = idx;
    if (!idx.weeks.some((w) => w.week_start === state.week)) state.week = idx.default_week;
    go(state.week, false);
  }).catch(() => { $("#cover").textContent = t("loadError"); });
})();

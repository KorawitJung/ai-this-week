// Motion graphics for a story beat, drawn in a 640x252 panel under the picture. Each kind is a pure function of
// the seconds since its beat began, so a render is repeatable. The words come from spec.graphics and the check
// refuses a number the story doesn't give.
const LIME = "#c6f432", CORAL = "#ff5a36", HAIR = "#ddd6c8", DIM = "#5c5f66", INK = "#121417";
const xml = s => String(s).replace(/[&<>"]/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]));
const ease = (t, from, len) => 1 - Math.pow(1 - Math.min(1, Math.max(0, (t - from) / len)), 3);
// Set by the clip: which language the panel's own notes are in.
const note = (en, th) => window.CLIP && window.CLIP.en ? en : th;
// English letters are wide where Thai's stacked marks take no room, so an English label shrinks to its space.
const fit = (s, size, room) => /[\u0e00-\u0e7f]/.test(s) ? size : Math.min(size, Math.floor(room / (0.6 * Math.max(1, String(s).length))));
const txt = (x, y, s, size = 28, fill = INK, anchor = "middle", o = 1) =>
  `<text x="${x}" y="${y}" font-size="${size}" font-weight="700" fill="${fill}" text-anchor="${anchor}" opacity="${o}">${xml(s)}</text>`;
// Cut a line into rows of at most `most` letters, between words.
const rows = (s, most) => String(s).split(" ").reduce((out, w) => {
  const cur = out[out.length - 1];
  if (cur && (cur + " " + w).length <= most) out[out.length - 1] = cur + " " + w; else out.push(w);
  return out;
}, []);
const ICONS = {   // 48x48 line icons
  alert: "M24 6 44 42H4ZM24 19v11M24 35v1", users: "M17 22a7 7 0 1 0 0-14 7 7 0 0 0 0 14ZM4 40c0-9 6-13 13-13s13 4 13 13M33 22a6 6 0 1 0-3-11M34 28c6 0 10 4 10 11",
  shield: "M24 4 42 11v13c0 10-8 17-18 20C14 41 6 34 6 24V11ZM16 24l6 6 11-12", doc: "M10 4h20l8 8v32H10ZM30 4v8h8M17 22h14M17 29h14M17 36h9",
  chip: "M13 13h22v22H13ZM20 20h8v8h-8ZM19 13V5M29 13V5M19 43v-8M29 43v-8M13 19H5M13 29H5M43 19h-8M43 29h-8", search: "M21 36a15 15 0 1 0 0-30 15 15 0 0 0 0 30ZM32 32l11 11",
  drop: "M24 4c9 12 14 18 14 25a14 14 0 0 1-28 0c0-7 5-13 14-25Z", bolt: "M27 4 9 27h13l-2 17 19-24H26Z", seed: "M24 5c11 9 14 17 14 23a14 14 0 0 1-28 0c0-6 3-14 14-23ZM24 18v14",
  tv: "M5 9h38v26H5ZM16 43h16", server: "M7 6h34v15H7ZM7 27h34v15H7ZM14 13h2M14 34h2M24 13h10M24 34h10", home: "M5 23 24 6l19 17M10 19v23h28V19M20 42V29h8v13",
  bottle: "M19 4h10v7H19ZM17 11h14l3 8v25H14V19ZM14 28h11M14 36h11", heart: "M24 42C10 31 5 24 5 17a9 9 0 0 1 19-4 9 9 0 0 1 19 4c0 7-5 14-19 25Z",
  star: "M24 5l6 12 13 2-9 9 2 14-12-6-12 6 2-14-9-9 13-2Z", book: "M24 11C18 6 11 6 5 8v31c6-2 13-2 19 3 6-5 13-5 19-3V8c-6-2-13-2-19 3ZM24 11v31", gavel: "M8 43h24M14 22 27 9M22 30 35 17M12 20l12 12M25 7l12 12M26 24l15 15",
};
// An icon named prop_ is one of the drawn pictures (pipeline/kit/): larger than a line icon, and in its own colours.
const drawn = name => String(name).startsWith("prop_");
const icon = (name, cx, cy, size, color, w = 3) => drawn(name)
  ? `<image class="art_" decoding="sync" href="../../pipeline/kit/${name}.webp" x="${cx - size * 1.25}" y="${cy - size * 1.25}" width="${size * 2.5}" height="${size * 2.5}"/>`
  : `<g transform="translate(${cx - size / 2} ${cy - size / 2}) scale(${size / 48})"><path d="${ICONS[name]}" fill="none" stroke="${color}" stroke-width="${w}" stroke-linecap="round" stroke-linejoin="round"/></g>`;

// A part waiting for its spoken cue is already there, faint, so the panel is never empty.
const seen = (g, k) => g.times ? 0.22 + 0.78 * k : k;

const GRAPHICS = {
  // nodes that pop in one after another; `join` draws the arrow or line between them
  // with `cues` in the spec, render passes `times`: when the voice reaches each part
  flow(g, t) {
    const n = g.nodes.length, gap = 640 / n, at = i => g.times ? g.times[i] : i * 0.55;
    return g.nodes.map((d, i) => {
      const cx = gap * (i + 0.5), k = ease(t, at(i), 0.45), on = i === (g.hot ?? n - 1), next = gap * (i + 1.5);
      const a = cx + 58, b = a + (next - 58 - a) * ease(t, at(i + 1) - 0.2, 0.4);
      const arm = !g.join || i === n - 1 ? "" : `<path d="M${a} 92H${b}" stroke="${DIM}" stroke-width="4"/>` +
        (b > a + 14 && g.join === "arrow" ? `<path d="M${b - 13} 81 ${b} 92 ${b - 13} 103" fill="none" stroke="${DIM}" stroke-width="4"/>` : "");
      const beat = 1 + 0.03 * Math.sin(t * 4 + i);
      return arm + `<g opacity="${seen(g, k)}" transform="translate(${cx} 92) scale(${(0.6 + 0.4 * k) * beat})">${drawn(d.icon) ? `<rect x="-34" y="52" width="68" height="9" rx="4" fill="${on ? LIME : "none"}"/>` : `<rect x="-50" y="-50" width="100" height="100" rx="6" fill="${on ? LIME : HAIR}"/>`}` +
        icon(d.icon, 0, 0, 58, INK) + `</g>` + txt(cx, 196, d.label, fit(d.label, 28, gap - 14), INK, "middle", seen(g, k));
    }).join("");
  },
  checklist(g, t, dur) {
    const step = Math.min(1.3, (dur - 0.8) / g.items.length), h = 252 / (g.items.length + 0.4), at = i => g.times ? g.times[i] : 0.15 + i * step;
    return g.items.map((s, i) => {
      const k = ease(t, at(i), 0.4), y = h * (i + 0.7);
      return `<g opacity="${seen(g, k)}" transform="translate(${-30 * (1 - k)} 0)"><rect x="34" y="${y - 20}" width="40" height="40" rx="5" fill="${LIME}"/>` +
        `<path d="M43 ${y}l8 9 14-17" fill="none" stroke="${INK}" stroke-width="5" stroke-dasharray="36" stroke-dashoffset="${36 * (1 - ease(t, at(i) + 0.2, 0.35))}"/>` +
        txt(96, y + 11, s, fit(s, 32, 530), INK, "start") + `</g>`;
    }).join("");
  },
  // one life line shown again at each turn of the story; `at` is the point reached
  timeline(g, t) {
    const n = g.points.length, x = i => 110 + i * 420 / (n - 1), room = Math.min(200, 420 / (n - 1) - 10), from = Math.max(0, g.at - 1);
    const head = x(from) + (x(g.at) - x(from)) * ease(t, 0.2, 1.1);
    return `<path d="M110 126H530" stroke="${HAIR}" stroke-width="8"/><path d="M110 126H${head}" stroke="${LIME}" stroke-width="8"/>` + g.points.map((p, i) => {
      const past = i <= g.at, now = i === g.at, r = now ? 13 + 3 * Math.sin(t * 5) : 10, o = now ? ease(t, g.at ? 0.9 : 0.2, 0.5) : past ? 0.55 : 0.18;
      return `<circle cx="${x(i)}" cy="126" r="${r}" fill="${now ? CORAL : past ? LIME : HAIR}"/>` + txt(x(i), 80, p.date, fit(p.date, now ? 28 : 20, room), INK, "middle", past ? o : 0) + txt(x(i), 186, p.label, fit(p.label, now ? 28 : 22, room), INK, "middle", o);
    }).join("");
  },
  // `count` dots, one of them the subject, for "one among many"
  dots(g, t) {
    const cols = 15, shown = Math.round(g.count * ease(t, 0.1, 1.6)), mine = Math.floor(g.count / 2) - 8;
    return Array.from({ length: g.count }, (_, i) => {
      const me = i === mine, x = 52 + (i % cols) * 38.3, y = 34 + Math.floor(i / cols) * 36;
      return `<circle cx="${x}" cy="${y}" r="${me ? 12 + 3 * Math.abs(Math.sin(t * 3)) : 11}" fill="${me ? LIME : "#b9b2a3"}" opacity="${i < shown || me ? 1 : 0.15}"/>`;
    }).join("") + `<circle cx="60" cy="211" r="11" fill="${LIME}"/>` + txt(84, 221, g.one, fit(g.one, 28, 250), INK, "start") + txt(600, 221, g.all, fit(g.all, 28, 240), DIM, "end", ease(t, 0.8, 0.5));
  },
  // rings going out from one point
  spread(g, t) {
    const rings = [0, 1, 2, 3].map(i => { const k = ((t * 0.45 + i / 4) % 1); return `<circle cx="150" cy="118" r="${40 + 190 * k}" fill="none" stroke="${CORAL}" stroke-width="4" opacity="${0.7 * (1 - k)}"/>`; }).join("");
    const k = ease(t, 0.7, 0.6);
    return `<clipPath id="pc"><rect width="285" height="252"/></clipPath><g clip-path="url(#pc)">${rings}</g><rect x="98" y="66" width="104" height="104" rx="6" fill="${LIME}"/>` + txt(150, 133, g.from, fit(g.from, 44, 96), INK) +
      `<g opacity="${k}" transform="translate(${40 * (1 - k)} 0)">` + txt(300, 112, g.label, fit(g.label, 34, 325), INK, "start") + txt(300, 160, g.to, fit(g.to, 44, 325), INK, "start") + `</g>`;
  },
  // a heart line that weakens and settles, then the closing words
  pulse(g, t, dur) {
    const end = dur * 0.6, w = 560 * Math.min(1, t / end);
    let d = "M40 92";
    for (let x = 0; x <= w; x += 4) { const p = x % 112, a = Math.max(0, 1 - x / 470) * 62; d += `L${40 + x} ${92 + (p < 40 ? 0 : p < 52 ? -a * (p - 40) / 12 : p < 68 ? -a + 1.6 * a * (p - 52) / 16 : p < 80 ? 0.6 * a * (80 - p) / 12 : 0)}`; }
    const k = ease(t, end * 0.75, 0.9);
    return `<path d="${d}" fill="none" stroke="${CORAL}" stroke-width="6" stroke-linejoin="round"/>` + txt(320, 208, g.label, fit(g.label, 38, 600), INK, "middle", k);
  },
  // a needle moving from one word to the other; a direction, never a measured value
  gauge(g, t) {
    const k = ease(t, 0.4, 1.6), a = Math.PI * (1 - (0.14 + 0.72 * k)) + 0.015 * Math.sin(t * 9), X = r => 320 + r * Math.cos(a), Y = r => 190 - r * Math.sin(a);
    return `<path d="M180 190A140 140 0 0 1 460 190" fill="none" stroke="${HAIR}" stroke-width="26"/><path d="M180 190A140 140 0 0 1 460 190" fill="none" stroke="${CORAL}" stroke-width="26" pathLength="100" stroke-dasharray="${14 + 72 * k} 100"/>` +
      `<path d="M320 190L${X(112)} ${Y(112)}" stroke="${INK}" stroke-width="8" stroke-linecap="round"/><circle cx="320" cy="190" r="14" fill="${INK}"/>` +
      txt(95, 200, g.from, fit(g.from, 30, 140), DIM) + txt(545, 200, g.to, fit(g.to, 30, 140), INK, "middle", 0.35 + 0.65 * k) + txt(320, 240, g.label || "", 24, DIM);
  },
  // a bar that stops before its goal; a direction, never a measured value
  goal(g, t) {
    const k = ease(t, 0.3, 1.8), w = 400 * k;
    return `<rect x="40" y="90" width="560" height="56" rx="6" fill="${HAIR}"/><rect x="40" y="90" width="${w}" height="56" rx="6" fill="${CORAL}"/><path d="M540 64V172" stroke="${INK}" stroke-width="6" stroke-dasharray="12 8"/>` +
      txt(540, 48, g.goal, fit(g.goal, 30, 190), INK) + txt(40, 66, g.label, fit(g.label, 30, 390), INK, "start") + txt(40, 214, note("Illustration, not to scale", "แผนภาพประกอบ ไม่ใช่สัดส่วนจริง"), 22, DIM, "start");
  },
  balance(g, t) {   // the right side is the heavier one
    const a = 13 * ease(t, 0.5, 1.2) + 1.2 * Math.sin(t * 3) * ease(t, 1.2, 1), r = a * Math.PI / 180, dy = 200 * Math.sin(r), dx = 200 * Math.cos(r);
    const pan = (x, y, s, hot) => `<rect x="${x - 112}" y="${y}" width="224" height="58" rx="6" fill="${hot ? LIME : HAIR}"/>` + txt(x, y + 39, s, fit(s, 27, 208), INK);
    return `<path d="M320 84V214M260 216H380" stroke="${DIM}" stroke-width="7"/><path d="M${320 - dx} ${84 - dy}L${320 + dx} ${84 + dy}" stroke="${INK}" stroke-width="8" stroke-linecap="round"/><circle cx="320" cy="84" r="12" fill="${CORAL}"/>` + pan(320 - dx, 84 - dy + 12, g.light) + pan(320 + dx, 84 + dy + 12, g.heavy, true);
  },
  loop(g, t) {   // two things feeding each other
    const k = ease(t, 0.2, 0.9), turn = 34 * t, p = i => { const q = (turn + i * 180) * Math.PI / 180; return `<circle cx="${320 + 150 * Math.cos(q)}" cy="${112 + 74 * Math.sin(q)}" r="9" fill="${CORAL}"/>`; };
    const box = (x, s, n, hot) => `<rect x="${x - 56}" y="60" width="112" height="104" rx="6" fill="${hot ? LIME : HAIR}"/>` + icon(n, x, 112, 60, INK) + txt(x, 206, s, fit(s, 28, 280));
    return `<ellipse cx="320" cy="112" rx="150" ry="74" fill="none" stroke="${DIM}" stroke-width="4" pathLength="100" stroke-dasharray="${100 * k} 100"/>${p(0)}${p(1)}` + box(170, g.a, g.icon_a || "chip", true) + box(470, g.b, g.icon_b || "search");
  },
  sign(g, t) {   // a generic squiggle, never anyone's real signature
    const k = ease(t, 0.5, 1.5);
    return `<rect x="120" y="22" width="400" height="208" rx="6" fill="#fff" stroke="${HAIR}" stroke-width="3"/><path d="M152 60H420M152 88H470" stroke="#c9c4b8" stroke-width="9"/><path d="M160 190H480" stroke="${INK}" stroke-width="3"/>` + txt(160, 218, g.label, fit(g.label, 22, 350), "#555", "start") +
      `<path d="M185 178c20-60 40-60 34-10s30-40 44-30-10 40 20 28 24-40 44-30-4 40 30 22 40-20 70-12" fill="none" stroke="${CORAL}" stroke-width="7" stroke-linecap="round" pathLength="100" stroke-dasharray="${100 * k} 100"/>`;
  },
  stamp(g, t) {
    const k = ease(t, 0.35, 0.3), s = 2.2 - 1.2 * k, size = fit(g.text, 48, 520), w = Math.min(600, Math.max(260, g.text.length * 27 * size / 48 + 60));
    return `<g opacity="${k}" transform="translate(320 108) rotate(-4) scale(${s})"><rect x="${-w / 2}" y="-52" width="${w}" height="104" rx="6" fill="${CORAL}"/>` + txt(0, 17, g.text, size, INK) + `</g>` + txt(320, 222, g.note || "", fit(g.note || "", 27, 600), INK, "middle", ease(t, 0.9, 0.5));
  },
  // The owner's drawn people. clip.html stands the pose on the panel's right side, so the words keep to the left 380.
  // Both kinds always say the drawing is AI-made. Nobody's mouth moves: the voice is the narrator's.
  character(g, t) {
    const k = ease(t, 0.1, 0.4), at = i => g.times ? g.times[i] : 0.7 + i * 0.6;
    return `<g opacity="${k}"><rect x="28" y="30" width="10" height="46" fill="${LIME}"/>` + txt(54, 66, g.label, fit(g.label, 38, 340), INK, "start") + `</g>` + (g.items || []).map((s, i) => {
      const j = ease(t, at(i), 0.35), y = 116 + i * 38;
      return `<g opacity="${seen(g, j)}" transform="translate(${-20 * (1 - j)} 0)"><rect x="28" y="${y - 16}" width="14" height="14" fill="${CORAL}"/>` + txt(54, y, s, fit(s, 25, 340), INK, "start") + `</g>`;
    }).join("") + txt(g.x || 28, 234, `${g.person} \u00b7 Made with AI`, 17, DIM, "start");
  },
  quote(g, t) {
    const size = g.quote.length > 60 ? 23 : g.quote.length > 40 ? 28 : 34, k = ease(t, 0.1, 0.4);
    return `<g opacity="${k}">` + rows(`\u201c${g.quote}\u201d`, Math.floor(372 / (0.56 * size))).map((r, i) => txt(28, 48 + i * size * 1.28, r, size, INK, "start")).join("") + `</g>` +
      txt(28, 184, g.person, fit(g.person, 22, 372), INK, "start", ease(t, 0.5, 0.4)) + txt(28, 208, g.from, fit(g.from, 18, 372), DIM, "start", ease(t, 0.5, 0.4)) + txt(28, 236, "Made with AI", 17, DIM, "start");
  },
  // a bare chat box: a file drops in, the request types itself, a large cursor presses send. No product's logo or
  // look, and it always says it is a mock-up, so nobody takes it for a screenshot.
  chat(g, t, dur) {
    const letters = [...new Intl.Segmenter("th").segment(g.ask)].map(s => s.segment), from = g.file ? 0.8 : 0.3;
    const len = Math.min(1.8, Math.max(0.6, dur - from - 1.4)), typed = Math.floor(letters.length * Math.min(1, Math.max(0, (t - from) / len)));
    const sent = from + len + 0.6, go = ease(t, sent - 0.6, 0.55), press = t > sent ? 1 - 0.15 * (1 - ease(t, sent, 0.35)) : 1, f = ease(t, 0.1, 0.5);
    const caret = typed < letters.length || t % 1 < 0.5 ? "|" : "";
    const file = g.file ? `<g opacity="${f}" transform="translate(0 ${-30 * (1 - f)})"><rect x="46" y="34" width="${70 + 15 * g.file.length}" height="50" rx="6" fill="${HAIR}"/>` +
      icon("doc", 72, 59, 32, INK) + txt(98, 68, g.file, 24, INK, "start") + `</g>` : "";
    return `<rect x="22" y="16" width="596" height="186" rx="14" fill="#fff" stroke="${DIM}" stroke-width="3"/>` + file +
      txt(46, g.file ? 126 : 84, letters.slice(0, typed).join("") + caret, fit(g.ask + "|", 32, 550), INK, "start") +
      `<g transform="translate(578 162) scale(${press})"><rect x="-27" y="-27" width="54" height="54" rx="8" fill="${t > sent ? CORAL : LIME}"/><path d="M0 14V-13M-12 -2 0 -14 12 -2" fill="none" stroke="${INK}" stroke-width="5" stroke-linecap="round" stroke-linejoin="round"/></g>` +
      `<path transform="translate(${400 + 180 * go} ${206 - 40 * go}) scale(1.7)" opacity="${go}" d="M0 0V30L8 23 13 35 19 32 14 21H24Z" fill="${INK}" stroke="#fff" stroke-width="2"/>` +
      txt(22, 236, note("Mock-up, not a real screen", "ภาพจำลอง ไม่ใช่หน้าจอจริง"), 22, DIM, "start");
  },
};
const drawGraphic = (g, t, dur) => {
  const body = GRAPHICS[g.type](g, t, dur);
  return `<svg viewBox="0 0 640 252">${body}${body.includes("kit/prop_") ? txt(28, 240, "Made with AI", 16, DIM, "start") : ""}</svg>`;
};

// Effects over a beat's picture, from `effects` in the spec: the owner's pictures (pipeline/kit/fx_*.webp), played as cartoon
// frames. x and y are the middle and `size` the width, in percent of the picture; motion_kit.py gives the start and the sound.
const MARKS = ["circle", "arrow", "cross", "underline"];
const FX_AT = { claude: [50, 50, 70], chatgpt: [50, 50, 70], gemini: [50, 50, 70], grok: [50, 50, 84], antigravity: [50, 48, 76], send: [50, 50, 76], tokens: [50, 50, 84], glitch: [50, 50, 90], levelup: [50, 50, 70], clash: [50, 50, 90], impact: [50, 50, 74], puff: [50, 52, 74], spark: [50, 48, 60], confetti: [50, 46, 100], crack: [50, 50, 96], alarm: [84, 24, 30], note: [50, 44, 78], card: [50, 46, 52], sticky: [50, 46, 46] };
const fxImg = (name, x, y, size, move = "", style = "") =>
  `<img class="art_" decoding="sync" src="${ART}fx_${name}.webp" style="position:absolute;left:${x}%;top:${y}%;width:${size}%;height:auto;object-fit:fill;transform:translate(-50%,-50%) ${move};${style}">`;
// four frames of `each` seconds; the last one stays for `hold` and fades. It grows a little inside each frame, so it never looks stuck
const play = (name, t, each, hold, [x, y, size], move = "") => {
  const f = Math.min(3, Math.floor(t / each)), end = each * 4, o = t < end ? 1 : 1 - (t - end) / Math.max(0.01, hold);
  return t < 0 || o <= 0 ? "" : fxImg(`${name}_${f + 1}`, x, y, size, `${move} scale(${(1 + 0.05 * Math.min(1, t / each - f)).toFixed(3)})`, `opacity:${o.toFixed(3)}`);
};
const papers = { note: ["paper_wide", [[12, 31], [88, 31]], 72, 38], card: ["paper_square", [[50, 14]], 64, 58], sticky: ["paper_sticky", [], 58, 48] };   // the sheet, its tapes, and the room for words, in percent of the sheet
const EFFECTS = {
  impact: (t, at) => play("impact", t, 0.09, 0.12, at),
  puff: (t, at) => play("puff", t, 0.11, 0.25, at),
  spark: (t, at) => play("spark", t, 0.09, 0.08, at) + play("spark", t - 0.55, 0.09, 0.1, at, "rotate(50deg)"),
  // three bursts, the outer two a moment later; the third frame hangs in the air and falls before the last one
  confetti: (t, [x, y, size]) => [[0, 0, 0.62], [0.16, -26, 0.5], [0.28, 26, 0.5]].map(([wait, dx, s]) => {
    const u = t - wait, f = u < 0.1 ? 1 : u < 0.24 ? 2 : u < 0.95 ? 3 : 4, fall = Math.max(0, u - 0.24);
    return u < 0 || u > 1.7 ? "" : fxImg(`confetti_${f}`, x + dx, y + 9 * fall * fall + (f === 4 ? -6 : 0), size * s, `scale(${(1 + 0.12 * Math.min(1, fall)).toFixed(3)})`, `opacity:${Math.min(1, (1.7 - u) / 0.4).toFixed(3)}`);
  }).join(""),
  crack: (t, [x, y, size]) => { const f = Math.min(3, Math.floor(t / 0.1)), j = 6 * Math.max(0, 1 - t / 0.5) * Math.sin(t * 70); return fxImg(`crack_${f + 1}`, x, y, size, `translateX(${j.toFixed(1)}px)`); },   // it stays broken
  alarm: (t, [x, y, size]) => { const k = ease(t, 0, 0.25), f = t < 0.2 ? 1 : [2, 3, 4, 3][Math.floor((t - 0.2) / 0.14) % 4]; return fxImg(`alarm_${f}`, x, y, size, `scale(${(0.6 + 0.4 * k).toFixed(3)})`, `opacity:${k.toFixed(3)}`); },
  // the lines change 6 times a second and no faster: quicker black flashes can harm people who are sensitive to them
  focus: t => t > 1 ? "" : fxImg(`focus_${Math.floor(t * 6) % 2 ? "b" : "a"}`, 50, 50, 101, "", `height:101%;opacity:${Math.min(1, (1 - t) / 0.25).toFixed(3)}`),
  blur: () => "",   // clip.html does this one: the whole beat leaves in a blur
  // a big drawn thing looks round the picture's lower corner. It says it is drawn, since the picture behind it may be real
  peek: (t, at, e) => {
    const k = Math.min(1.06, hop(t, 0, 0.5)), left = e.side === "left", s = left ? -1 : 1;
    return `<img class="art_" decoding="sync" src="${ART}prop_${e.prop}.webp" style="position:absolute;${left ? "left" : "right"}:-9%;bottom:-16%;height:96%;width:auto;transform:translate(${(s * 80 * (1 - k)).toFixed(1)}%,${(50 * (1 - k)).toFixed(1)}%) rotate(${(-s * (9 + 2 * Math.sin(t * 2.4))).toFixed(2)}deg)">` +
      `<span class="lab ai" style="${left ? "left:auto;right:0" : ""}">Drawing made with AI</span>`;
  },
  speed: t => t > 0.6 ? "" : fxImg(`speed_${Math.floor(t * 12) % 2 ? "b" : "a"}`, -60 + 220 * t / 0.6, 50, 120, "", "height:104%;-webkit-mask-image:linear-gradient(90deg,transparent,#000 40%);mask-image:linear-gradient(90deg,transparent,#000 40%)"),
};
// the AI set: four frames once; what builds something stays on its last frame a little longer. Five wear a brand's colours
for (const [m, each, hold] of [["claude", 0.11, 0.2], ["chatgpt", 0.13, 0.25], ["gemini", 0.13, 0.25], ["grok", 0.09, 0.15], ["antigravity", 0.2, 0.35], ["send", 0.17, 0.4], ["tokens", 0.18, 0.7], ["glitch", 0.12, 0.12],
  ["levelup", 0.17, 0.6], ["clash", 0.13, 0.25]]) EFFECTS[m] = (t, at) => play(m, t, each, hold, at);
// a pen mark draws itself: the ring follows its own line round, the rest open from their left end
for (const m of MARKS) EFFECTS[m] = (t, [x, y, size], e) => {
  const k = 100 * ease(t, 0, 0.55), mask = m === "circle" ? `conic-gradient(from 25deg,#000 ${k}%,transparent ${k}%)` : `linear-gradient(90deg,#000 ${k}%,transparent ${k}%)`;
  return fxImg(`mark_${m}`, x, y, size, `rotate(${e.turn || 0}deg)`, `-webkit-mask-image:${mask};mask-image:${mask}`);
};
// a sheet lands a little askew with its words, then the tape goes on
for (const [m, [sheet, tapes, roomW, roomH]] of Object.entries(papers)) EFFECTS[m] = (t, [x, y, size], e, w) => {
  const k = ease(t, 0, 0.22), px = w * size / 100, W = px * roomW / 100, H = px * roomH / 100, tilt = e.turn ?? (m === "note" ? -2 : 3), long = Math.max(...e.text.split(/\s+/).map(s => s.length));
  let font = Math.min(px * 0.24, W / (0.62 * long));
  while (rows(e.text, Math.floor(W / (0.62 * font))).length * font * 1.18 > H) font *= 0.95;   // the longest word fits the width, all the lines the sheet
  return `<div style="position:absolute;left:${x}%;top:${y}%;width:${px}px;height:${px}px;transform:translate(-50%,-50%) rotate(${tilt}deg) scale(${(1.3 - 0.3 * k).toFixed(3)});opacity:${Math.min(1, k * 1.5).toFixed(3)}">` + fxImg(sheet, 50, 50, 100) +
    `<div style="position:absolute;left:${(100 - roomW) / 2}%;top:${(100 - roomH) / 2}%;width:${roomW}%;height:${roomH}%;display:flex;align-items:center;justify-content:center;text-align:center;font:700 ${font.toFixed(1)}px/1.18 var(--sans);color:${INK}">${xml(e.text)}</div>` +
    tapes.map(([a, b], i) => t < 0.28 + i * 0.12 ? "" : fxImg("paper_tape", a, b, 24, `rotate(${i ? 38 : tapes.length > 1 ? -38 : -4}deg)`)).join("") + `</div>`;
};
// Beside a graphic the picture is only 0.58 as tall, so what the spec doesn't size comes smaller there.
const drawEffect = (e, t, w, h) => {
  const [x, y, size] = FX_AT[e.name] || [50, 50, 50];
  return t < 0 ? "" : EFFECTS[e.name](t, [e.x ?? x, e.y ?? y, e.size ?? (h < w * 0.8 && e.name !== "confetti" ? size * 0.76 : size)], e, w);
};

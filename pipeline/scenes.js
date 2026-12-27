// Drawn places for the picture box, for a beat no honest footage exists for, and as a set behind a drawn person. The owner's
// pictures (pipeline/kit/scene_*.webp, made with Gemini), so each says "Made with AI" on screen. The camera moves in on the
// action, which sits on the left; the right 40% is calm for a person to stand in. A place not listed below just has the camera.
const ART = "../../pipeline/kit/", SCENE_W = 1360, SCENE_H = 765;
// the middle of the action, in pixels of the picture
const LOOK = {
  capitol: [400, 400], datacenter: [500, 400], courtroom: [540, 420], soc: [470, 400], stage: [545, 400], desk: [540, 330],
  press_room: [470, 440], newsroom: [430, 420], chip_fab: [450, 420], port: [430, 420], robot_factory: [500, 450], office: [420, 450],
  arena: [420, 400], race: [430, 400], coder_room: [400, 400], agent_office: [380, 470], server_city: [400, 400], zero_gravity: [470, 400], library: [420, 420], app_street: [420, 420],
};
// what stands in front of a place and slides the other way, for depth
const FRONT = { stage: "fg_audience", press_room: "fg_press_mics", courtroom: "fg_court_rail" };
// the blank screens: their four corners from the top left, clockwise. `text` in the spec goes on them
const SCREENS = {
  stage: [[324, 251], [766, 140], [766, 547], [324, 547]],
  desk: [[414, 187], [675, 187], [675, 328], [414, 328]],
  newsroom: [[246, 181], [610, 197], [610, 410], [246, 415]],
  arena: [[223, 100], [509, 124], [509, 299], [223, 291]],
};
const poly = (pts, fill, o) => `<path d="M${pts.map(p => p.join(" ")).join("L")}Z" fill="${fill}" opacity="${o.toFixed(3)}"/>`;
const wave = (t, speed, from, to) => from + (to - from) * (0.5 + 0.5 * Math.sin(t * speed));
const rnd = n => { const x = Math.sin(n * 127.1 + 311.7) * 43758.5453; return x - Math.floor(x); };   // the same every render
// what moves in the picture itself, drawn over it
const LIFE = {
  stage: t => [[258, 82, 420, 0.7], [398, 116, 640, 0.9]].map(([x, y, to, s]) => {   // the two spotlights sweep
    const a = to + 70 * Math.sin(t * s);
    return poly([[x - 12, y], [x + 12, y], [a + 110, 640], [a - 110, 640]], "#fff3d0", 0.13);
  }).join(""),
  desk: t => [0, 1].map(i =>   // the mug steams and the lamp breathes
    `<path d="M${352 + i * 16} ${366 - 4 * i}q${8 * Math.sin(t * 2 + i)}-12 0-24t0-24" fill="none" stroke="#fff" stroke-width="4" stroke-linecap="round" opacity="${wave(t, 2 + i, 0.25, 0.65).toFixed(2)}"/>`
  ).join("") + poly([[318, 236], [366, 212], [470, 400], [250, 400]], "#ffe9b0", wave(t, 1.3, 0.05, 0.14)),
  soc: t => poly([[524, 281], [618, 289], [614, 359], [520, 351]], "#fff", Math.max(0, Math.sin(t * 5)) * 0.4),   // the one screen in alarm
  press_room: t => [0.7, 1.05, 2.6].map(at =>   // press cameras flash: two, then one
    poly([[0, 0], [SCENE_W, 0], [SCENE_W, SCENE_H], [0, SCENE_H]], "#fff", 0.3 * Math.max(0, 1 - Math.abs(t - at) / 0.09))).join(""),
};
// The CSS transform that lays a w by h box on four corners.
function onto(w, h, [[x0, y0], [x1, y1], [x2, y2], [x3, y3]]) {
  const dx1 = x1 - x2, dx2 = x3 - x2, dy1 = y1 - y2, dy2 = y3 - y2, sx = x0 - x1 + x2 - x3, sy = y0 - y1 + y2 - y3, d = dx1 * dy2 - dx2 * dy1;
  const g = (sx * dy2 - dx2 * sy) / d, i = (dx1 * sy - sx * dy1) / d;
  return `matrix3d(${[(x1 - x0 + g * x1) / w, (y1 - y0 + g * y1) / w, 0, g / w, (x3 - x0 + i * x3) / h, (y3 - y0 + i * y3) / h, 0, i / h, 0, 0, 1, 0, x0, y0, 0, 1].map(v => v.toFixed(8)).join()})`;
}
// A big screen shows its words, or bars that move when there are none. The desk's shows lines being written, under its title.
const written = (w, text, t) => `<rect width="${w}" height="46" fill="#fff" opacity=".1"/>` + [CORAL, "#e6d9a8", LIME].map((c, i) => `<circle cx="${28 + i * 26}" cy="23" r="8" fill="${c}"/>`).join("") +
  (text ? txt(300, 32, text, fit(text, 28, 380), "#f5f1e8") : "") + Array.from({ length: 7 }, (_, i) => {
    const go = Math.min(1, Math.max(0, (t - 0.3 - i * 0.42) / 0.4));
    return `<rect x="${28 + (i % 3) * 26}" y="${72 + i * 29}" width="${(130 + 270 * rnd(i + 3)) * go}" height="14" rx="4" fill="${i === 2 ? LIME : i === 5 ? CORAL : "#8a939c"}"/>`;
  }).join("");
const titled = (w, h, text, k) => `<g opacity="${k}">` + txt(w / 2, h / 2 + 24, text, fit(text, 120, w - 60), "#f5f1e8") + `<rect x="${w / 2 - 110 * k}" y="${h / 2 + 62}" width="${220 * k}" height="12" fill="${LIME}"/></g>`;
const moving = (h, t) => Array.from({ length: 9 }, (_, i) => {
  const b = 40 + 190 * Math.abs(Math.sin(t * 1.6 + i * 0.9)), hot = i === 5;
  return `<rect x="${95 + i * 51}" y="${h - 60 - b}" width="32" height="${b}" rx="5" fill="${hot ? LIME : "#f5f1e8"}" opacity="${hot ? 0.9 : 0.35}"/>`;
}).join("");
function screenHtml(name, text, t) {
  const [w, h] = name === "desk" ? [520, 282] : [640, 400], show = name === "desk" ? written(w, text, t) : text ? titled(w, h, text, ease(t, 0.3, 0.5)) : moving(h, t);
  return `<svg viewBox="0 0 ${w} ${h}" style="position:absolute;left:0;top:0;width:${w}px;height:${h}px;transform-origin:0 0;transform:${onto(w, h, SCREENS[name])};font-family:var(--sans)">${show}</svg>`;
}
// The place in a box of w by h pixels, t seconds into a beat of dur seconds.
function drawPlace(box, s, t, dur, w, h) {
  const o = typeof s === "string" ? { name: s } : s, p = Math.min(1, t / Math.max(3, dur)), front = FRONT[o.name];
  if (box.dataset.i !== `scene ${o.name}`) {   // the pictures stay in the page; only what moves is drawn again
    box.innerHTML = `<div style="position:absolute;left:0;top:0;width:${SCENE_W}px;height:${SCENE_H}px;transform-origin:0 0"><img class="art_" decoding="sync" src="${ART}scene_${o.name}.webp"><div></div></div>` +
      (front ? `<img class="art_" decoding="sync" src="${ART}${front}.webp" style="position:absolute;left:-6%;bottom:0;width:112%;height:auto">` : "") + `<span class="lab ai">Made with AI</span>`;
    box.dataset.i = `scene ${o.name}`;
  }
  const z = Math.max(w / SCENE_W, h / SCENE_H) * (1.01 + 0.07 * p), [lx, ly] = LOOK[o.name] || [470, 400];
  const x = Math.min(SCENE_W - w / z, Math.max(0, lx - 90 + 150 * p - w / z / 2)), y = Math.min(SCENE_H - h / z, Math.max(0, ly - h / z / 2));
  box.firstChild.style.transform = `scale(${z}) translate(${-x}px,${-y}px)`;
  box.firstChild.lastChild.innerHTML = (LIFE[o.name] ? `<svg viewBox="0 0 ${SCENE_W} ${SCENE_H}" style="position:absolute;left:0;top:0;width:100%;height:100%">${LIFE[o.name](t)}</svg>` : "") + (SCREENS[o.name] ? screenHtml(o.name, String(o.text || ""), t) : "");
  if (front) box.children[1].style.transform = `translate(${(w * (0.03 - 0.06 * p)).toFixed(2)}px,${((h < w * 0.8 ? w * 0.07 : 0) + (front === "fg_audience" ? 3 + 3 * Math.sin(t * 2.4) : 0)).toFixed(2)}px)`;   // lower in the short picture, so the action shows over it
}

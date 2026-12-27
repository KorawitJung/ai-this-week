// The motion kit: icons and graphics for what the clips tell most often. Counted over the 449 beats of the first 54 clips
// (2026-12-26): claims, figures, laws and lawsuits, dates, attacks, places, comparisons and shares. Loaded after
// graphics.js and drawn the same way, as pure functions of the seconds since the beat began. motion_kit.py checks the fields.
Object.assign(ICONS, {
  person: "M24 22a8 8 0 1 0 0-16 8 8 0 0 0 0 16ZM8 42c0-10 7-15 16-15s16 5 16 15",
  robot: "M10 17h28v20H10ZM24 17V9M24 9a2 2 0 1 0 0-4 2 2 0 0 0 0 4ZM18 25v3M30 25v3M18 33h12M5 23v8M43 23v8",
  arm: "M6 42h22M17 42V33M17 33 10 19M10 19 28 8M28 8 36 17M29 25l1-6 6-2 6 3v6",
  lock: "M11 21h26v21H11ZM16 21v-6a8 8 0 0 1 16 0v6M24 29v6",
  unlock: "M11 21h26v21H11ZM16 21v-6a8 8 0 0 1 15-4M24 29v6",
  key: "M15 33a9 9 0 1 0 0-18 9 9 0 0 0 0 18ZM24 24h19v8M35 24v6",
  globe: "M24 43a19 19 0 1 0 0-38 19 19 0 0 0 0 38ZM5 24h38M24 5c8 8 8 30 0 38M24 5c-8 8-8 30 0 38",
  flag: "M10 44V5M10 8h28l-6 9 6 9H10",
  money: "M24 43a19 19 0 1 0 0-38 19 19 0 0 0 0 38ZM30 18c-1-3-3-4-6-4-4 0-6 2-6 5 0 6 12 4 12 10 0 3-2 5-6 5-3 0-5-1-6-4M24 10v4M24 34v4",
  calendar: "M6 10h36v32H6ZM6 19h36M15 5v9M33 5v9M14 27h4M22 27h4M30 27h4M14 35h4M22 35h4",
  clock: "M24 43a19 19 0 1 0 0-38 19 19 0 0 0 0 38ZM24 13v11l8 5",
  check: "M24 43a19 19 0 1 0 0-38 19 19 0 0 0 0 38ZM15 25l6 6 12-14",
  cross: "M24 43a19 19 0 1 0 0-38 19 19 0 0 0 0 38ZM17 17l14 14M31 17 17 31",
  chat: "M5 8h38v26H22l-10 9v-9H5ZM14 18h20M14 25h13",
  phone: "M14 4h20v40H14ZM21 38h6",
  laptop: "M9 9h30v22H9ZM4 39h40l-5-8H9Z",
  code: "M16 14 5 24l11 10M32 14l11 10-11 10M27 9l-6 30",
  mail: "M5 10h38v28H5ZM5 12l19 15 19-15",
  camera: "M5 14h9l4-6h12l4 6h9v26H5ZM24 34a8 8 0 1 0 0-16 8 8 0 0 0 0 16Z",
  play: "M5 8h38v32H5ZM20 17v14l12-7Z",
  mic: "M24 30a7 7 0 0 0 7-7V11a7 7 0 0 0-14 0v12a7 7 0 0 0 7 7ZM10 23a14 14 0 0 0 28 0M24 37v7M17 44h14",
  gear: "M24 35a11 11 0 1 0 0-22 11 11 0 0 0 0 22ZM24 28a4 4 0 1 0 0-8 4 4 0 0 0 0 8ZM24 5v8M24 35v8M5 24h8M35 24h8M11 11l5 5M32 32l5 5M37 11l-5 5M16 32l-5 5",
  school: "M3 19 24 9l21 10-21 10ZM12 24v11c7 6 17 6 24 0V24M45 19v13",
  building: "M9 43V6h20v37M29 18h11v25M4 43h40M15 14h2M22 14h2M15 22h2M22 22h2M15 30h2M22 30h2M34 26h1M34 34h1",
  capitol: "M5 43h38M9 37h30M12 37V26M20 37V26M28 37V26M36 37V26M8 26h32M13 26c0-9 5-13 11-13s11 4 11 13M24 13V5",
  scales: "M24 6v36M14 42h20M9 14h30M9 14 3 28h12ZM39 14l-6 14h12Z",
  factory: "M5 43V22l12 8v-8l12 8V7h12v36ZM13 37h3M22 37h3M33 37h3",
  plane: "M21 28 5 23v-4l16 1V9c0-5 6-5 6 0v11l16-1v4l-16 5-1 9 5 4v3l-7-2-7 2v-3l5-4Z",
  car: "M6 35V24l6-11h24l6 11v11ZM6 24h36M12 35v5M36 35v5M13 30h3M32 30h3",
  cloud: "M13 38a9 9 0 0 1-1-18 13 13 0 0 1 25 2 8 8 0 0 1 0 16Z",
  chart: "M6 6v36h37M15 34V24M24 34V14M33 34V20",
  glasses: "M5 19h38M12 33a7 7 0 1 0 0-14 7 7 0 0 0 0 14ZM36 33a7 7 0 1 0 0-14 7 7 0 0 0 0 14ZM19 25c2-3 8-3 10 0",
  eye: "M3 24C9 14 16 10 24 10s15 4 21 14c-6 10-13 14-21 14S9 34 3 24ZM24 30a6 6 0 1 0 0-12 6 6 0 0 0 0 12Z",
  bug: "M24 42c7 0 11-5 11-13v-9H13v9c0 8 4 13 11 13ZM16 20c0-6 3-9 8-9s8 3 8 9M24 20v22M13 26H5M13 34l-7 4M35 26h8M35 34l7 4M18 12l-4-6M30 12l4-6",
  box: "M5 14 24 5l19 9v20l-19 9-19-9ZM5 14l19 9 19-9M24 23v20",
  power: "M24 5v18M14 12a16 16 0 1 0 20 0",
});

// "$67.50" is 67.5 and "8.8M" is 8,800,000, so bars are drawn to scale. motion_kit.amount() reads figures the same way.
const amount = s => {
  const m = String(s).replace(/,/g, "").match(/(\d+(?:\.\d+)?)\s*(k|m|b|t|thousand|million|billion|trillion)?\b/i);
  return m ? Number(m[1]) * ({ k: 1e3, m: 1e6, b: 1e9, t: 1e12 }[(m[2] || "")[0]?.toLowerCase()] || 1) : 0;
};
const partAt = (g, i, from, step) => g.times ? g.times[i] : from + i * step;

// Longitude and latitude of the places the news names. One pin each: a place, never a border.
const PLACES = {
  "US": [-98, 39], "Washington": [-77, 39], "California": [-120, 37], "Canada": [-106, 56], "Mexico": [-102, 23], "Brazil": [-52, -10],
  "UK": [-1.5, 52.5], "London": [0, 51.5], "Ireland": [-8, 53], "France": [2.5, 47], "Germany": [10, 51], "Netherlands": [5, 52], "Belgium": [4.5, 50.8], "EU": [9, 50],
  "Spain": [-4, 40], "Italy": [12.5, 42.5], "Switzerland": [8, 47], "Norway": [9, 61], "Sweden": [15, 61], "Finland": [26, 63], "Poland": [19, 52], "Ukraine": [31, 49],
  "Russia": [60, 58], "Turkey": [35, 39], "Israel": [35, 31.5], "Saudi Arabia": [45, 24], "UAE": [54, 24], "Egypt": [30, 27], "Nigeria": [8, 9.5], "Kenya": [38, 0],
  "South Africa": [24, -29], "India": [79, 22], "China": [104, 35], "Beijing": [116.4, 40], "Shanghai": [121.4, 31.2], "Hong Kong": [114.2, 22.3], "Taiwan": [121, 23.7],
  "Japan": [138, 36.5], "South Korea": [127.8, 36.3], "Thailand": [101, 15.5], "Vietnam": [107, 15], "Malaysia": [102, 4], "Singapore": [103.8, 1.4],
  "Indonesia": [113, -2], "Philippines": [122, 13], "Australia": [134, -25], "New Zealand": [172, -42],
};
// A coarse outline of the land, drawn by hand and shown only as a field of dots: enough to know the continent.
const LAND = [
  [-168,66,-162,70,-156,71,-141,70,-128,70,-115,68,-108,68,-95,72,-85,69,-82,67,-87,64,-94,61,-93,58,-87,56,-82,55,-80,51,-79,54,-77,57,-78,62,-72,62,-69,59,-65,59,-62,56,-57,53,-60,50,-66,50,-65,48,-61,46,-66,44,-70,43,-70,41,-74,40,-76,37,-76,35,-81,31,-80,25.5,-82,28,-84,30,-90,29.5,-94,29.5,-97,27,-97,22,-95,18.5,-91,18.5,-90,21,-87,21,-88,16,-83.5,15,-83.5,11,-79.5,9.3,-77.5,8.5,-80,7.5,-85,10,-88,13,-93,15,-96,16,-102,18,-105.5,20,-106,23,-109,26,-112,30,-114.5,31,-111,25,-110,23,-112,25,-115,29,-117,32.5,-121,35,-124,40,-124,47,-127,51,-131,55,-135,58,-140,60,-146,61,-151,60,-154,58,-160,56,-164,55,-158,58,-162,59,-166,62,-161,64],
  [-88,73,-78,73,-68,70,-62,66,-66,62.5,-73,64.5,-73,68,-85,70], [-117,73,-105,73,-101,69,-114,69.5],
  [-55,60,-43,60,-40,65,-25,70,-20,75,-20,80,-60,80,-68,76,-58,75,-54,70,-53,66],
  [-77.5,8.5,-72,12,-62,10.5,-52,5,-50,0,-44,-2.5,-35,-6,-35,-9,-39,-13,-39,-18,-41,-22,-48,-25.5,-49,-29,-54,-34,-58,-35,-57,-38,-62,-39,-65,-42,-67,-46,-69,-51,-68,-54.5,-73,-53,-75,-48,-73,-41,-73.5,-37,-71.5,-30,-70,-18.5,-76,-14,-81,-6,-80,-2,-80,1,-77.5,4],
  [-6,36,3,37,10,37.3,11,33.5,20,31,25,32,32,31,34,28,37,21,39,15,43,12,51,12,48,5,42,-2,39,-6,41,-15,35,-20,35.5,-24,32.5,-27,30,-31,26,-34,18.5,-34.5,15,-27,12,-17,13.5,-9,9,-1,9.5,4,4.5,6.3,-2,5,-8,4.5,-13,8.5,-17,14.5,-17,21,-13,27.5,-9.5,31],
  [44,-16,49.5,-12.5,50,-16,47,-25,44,-24],
  [-9,43.5,-9,37,-5.5,36,-2,37,0,39,3,42,5,43.3,8.5,44.3,10.5,43,12.5,41.7,15.5,39.5,16,38,18,40,14,42.5,12.5,44.5,13.5,45.5,16,43.5,19,42,20,39.5,22.5,36.5,24,38,23,40.3,26,40.8,26.5,39,27.5,37,31,36.3,36,36.5,35.5,33,34.3,31.2,33,30,34.8,28.5,35,29.5,38.5,22,42.5,15,44,12.7,52,16.5,59.5,22.5,56.5,24.5,54,24.2,51.5,25.5,50,27,48,30,51,28,54,26.7,57,27,61.5,25.2,67,24.8,70,21,73,19,75,12,77.5,8.2,80,13,80.3,15.5,85,20,88.5,21.8,92,21,94.3,16,97,17,98.5,12,98.3,8,101,3,103.7,1.3,103.3,4.5,100.5,7.5,99.7,11,100.5,13.3,103,11,105,8.7,107,10.5,109.2,12,107,17,106,20,108.5,21.6,111,21.4,114,22.3,117,23.5,120,26.5,122,30,120.5,33,119.3,35,122.3,37,118.5,38,121.5,40.5,122,39,125,39.6,125,37.7,126.5,34.5,129.2,35.3,129,38,127.7,39.8,130.5,42.3,135,43.5,140,48,141,53,136,54.5,141,58.5,152,59,156,61.5,163,62,160,58,156,55,156.5,51,160,53,162.5,57,165,60,171,60,179,62.5,180,65,190,66,180,69,170,69.7,160,69.7,150,71.5,140,72.5,130,71,120,73,113,74,104,77.5,90,75.5,80,73,70,73,68,68.5,60,69,54,68.5,45,68,43,66.3,40,64.7,38,64,33,66.7,41,66.5,41,67.8,33,69.4,26,71,18,69.5,13,66,10,63.8,5,61.5,6,58.2,10.5,59,11.5,57,13,55.5,16.5,56.5,18.5,60,17.3,61.5,21,64.5,24.5,65.7,21.5,62,22,60.2,28,60.3,23.5,59,24,57.2,21.3,56.5,20,54.5,14,54,10.5,54,10,57.5,8,56.5,8.5,54,5,53,3,51.3,-1,49.7,-4.7,48.4,-1.3,46.5,-1.5,43.5],
  [-5.5,50,1.5,51.3,0,53.5,-2,56,-2,57.6,-5,58.6,-6,56,-3,54,-4.5,52.5], [-10,52,-6,52.3,-6,55,-9,54.5], [-24,65.5,-18,63.4,-13.5,65,-16,66.5],
  [130,32,132,33.5,136,33.6,140.5,35.3,141.8,39.5,141,41.5,139.5,38.5,136.5,37,132.5,35.5,129.7,33.5], [140,42,145.5,43.3,142,45.5], [120,23,121,22,122,25,121,25.3],
  [120,18.5,122,18.5,124,13,126.5,7,122,7.5,122,10,120,14], [109,1.5,113,3.5,117,7,119,5,117.5,0,116,-4,110,-3], [95.3,5.6,98,4,104,-2,106,-6,102,-4.5],
  [105,-6,108,-6.5,114.5,-7.7,114.5,-8.7,108,-8], [119,-1,121,1,125,1.5,121,-1,123,-5,119.5,-5.5], [131,-1,135,-3,141,-2.5,147,-6,150.5,-10.5,144,-8,138,-8.3,133,-4], [80,9.5,82,7,80.5,6],
  [114,-22,122,-18,126,-14,130,-12,136.5,-12,136,-15,140.5,-17.5,142.5,-11,146,-19,153,-25,153,-31,150,-37.5,144,-38.5,138,-35.5,135.5,-34.7,131,-31.5,124,-33,118,-35,115,-34,115.5,-31],
  [145,-41,148,-41,147,-43.5], [173,-35,178.5,-38,175,-41.5,174.5,-38], [173,-40.7,174,-42,170,-46.5,167,-46], [-85,22,-80,23,-74,20,-78,20.5], [-74,19.5,-69,19,-71,18], [52,71,56,71,68,77,62,76.5],
];
const WATER = [[28,43.5,31,46.5,37,47,38,44.5,41.5,42,38,41,31,41.3,28.5,41.5], [47,44.5,51,47,53,45,51,43,53.5,40,53.8,37,50,37.3,49,41]];
const inside = (p, x, y) => {
  let hit = false;
  for (let i = 0, j = p.length - 2; i < p.length; j = i, i += 2)
    if ((p[i + 1] > y) !== (p[j + 1] > y) && x < (p[j] - p[i]) * (y - p[i + 1]) / (p[j + 1] - p[i + 1]) + p[i]) hit = !hit;
  return hit;
};
const mapX = lon => (lon + 170) * 640 / 360, mapY = lat => 6 + (78 - lat) * 640 / 360;
const LAND_DOTS = (() => {   // one path of round dots, worked out once
  let d = "";
  for (let lat = 77; lat > -56; lat -= 2) for (let lon = -169; lon < 190; lon += 2)
    if (LAND.some(p => inside(p, lon, lat)) && !WATER.some(p => inside(p, lon, lat))) d += `M${mapX(lon).toFixed(1)} ${mapY(lat).toFixed(1)}h0`;
  return d;
})();

// Drawn props (pipeline/kit/prop_*.webp). The ones that can say something have a blank face: its left, top, width and height in
// parts of the picture, and how far it leans. `text` in the spec goes there.
const FACES = {
  phone_blank: [0.33, 0.15, 0.34, 0.68],
  laptop_blank: [0.21, 0.23, 0.58, 0.37],
  window_blank: [0.15, 0.29, 0.7, 0.47],
  app_tile: [0.22, 0.21, 0.52, 0.52],
  calendar: [0.21, 0.37, 0.58, 0.44],
  price_tag: [0.37, 0.31, 0.46, 0.3, -14],
  speech_bubble: [0.18, 0.22, 0.64, 0.45],
  coin: [0.26, 0.26, 0.48, 0.48],
  folder: [0.22, 0.44, 0.58, 0.32, 0, "#f5f1e8"],
};
const SIZE = 290;   // a prop's picture in the panel; the thing itself fills about three quarters of it
const pic = (name, extra = "", s = SIZE) => `<image class="art_" decoding="sync" href="../../pipeline/kit/prop_${name}.webp" x="${-s / 2}" y="${-s / 2}" width="${s}" height="${s}" ${extra}/>`;
const at_ = (move, body) => `<g transform="${move}">${body}</g>`;
const hop = (t, from, len) => { const k = Math.min(1, Math.max(0, (t - from) / len)) - 1; return 1 + 2.7 * k * k * k + 1.7 * k * k; };   // 0 to 1, a little past it, and back
const hits = (t, at, x, y, r, flat = 0.6) => { const k = (t - at) / 0.3; return k < 0 || k > 1 ? "" : [-150, -115, -65, -30].map(a => { const c = Math.cos(a * Math.PI / 180), s = Math.sin(a * Math.PI / 180), n = r * (1 + 0.5 * k); return `<path d="M${x + c * n} ${y + s * n * flat}L${x + c * (n + 22)} ${y + s * (n + 22) * flat}" stroke="${CORAL}" stroke-width="7" stroke-linecap="round" opacity="${1 - k}"/>`; }).join(""); };
const swap = (before, after, t, at = 0.9) => t < at ? at_(`scale(${1 - 0.05 * ease(t, at - 0.2, 0.2)})`, pic(before)) : at_(`rotate(${5 * Math.sin((t - at) * 38) * Math.max(0, 1 - (t - at) / 0.35)}) scale(${1 + 0.1 * Math.max(0, 1 - (t - at) / 0.25)})`, pic(after));
// What each prop does; the rest drop in and float. motion_kit.ACTS has the sound of each, at the same second.
const PROP_ACTS = {
  gavel(t) {   // swings about the end of its handle onto the block, at 0.75 s
    const up = 10 * ease(t, 0.15, 0.35), down = t < 0.62 ? 0 : Math.min(1, (t - 0.62) / 0.13) ** 2, back = 9 * Math.sin(Math.PI * Math.min(1, Math.max(0, (t - 0.75) / 0.3))), jolt = t > 0.75 ? 3 * Math.sin((t - 0.75) * 60) * Math.max(0, 1 - (t - 0.75) / 0.25) : 0;
    return at_(`translate(-45 ${94 + jolt})`, pic("gavel_block", "", 160)) + hits(t, 0.75, -45, 76, 56) + at_(`translate(92 34) rotate(${up - (43 + up) * down + back}) scale(.7)`, `<g transform="translate(-91 -86)">${pic("gavel")}</g>`);
  },
  rubber_stamp(t) {   // comes down at 0.55 s, presses, and lifts a little
    const y = t < 0.4 ? -70 * (1 - 0.15 * ease(t, 0.1, 0.3)) : -60 * (1 - Math.min(1, (t - 0.4) / 0.15) ** 2), squash = t > 0.55 ? 0.07 * Math.max(0, 1 - (t - 0.55) / 0.25) : 0;
    return `<rect x="-88" y="86" width="176" height="12" rx="6" fill="${CORAL}" opacity="${t > 0.55 ? 1 : 0}"/>` + at_(`translate(0 ${y + 8 + 60 * squash - (t > 0.8 ? 14 * ease(t, 0.8, 0.4) : 0)}) scale(${1 + squash} ${1 - squash})`, pic("rubber_stamp")) + hits(t, 0.55, 0, 70, 96);
  },
  lock_open: t => swap("lock_closed", "lock_open", t),
  lock_closed: t => swap("lock_open", "lock_closed", t),
  shield_cracked: t => swap("shield_whole", "shield_cracked", t) + hits(t, 0.9, 0, 0, 112, 1),
  shield_whole: t => at_(`translate(${t > 0.9 ? 10 * Math.max(0, 1 - (t - 0.9) / 0.4) * Math.cos((t - 0.9) * 24) : 0} 0)`, pic("shield_whole")) + hits(t, 0.9, 0, 0, 112, 1),   // takes a blow and holds
  coins_high: t => t < 0.9 ? pic("coins_low") : at_(`translate(0 108) scale(1 ${0.47 + 0.53 * hop(t, 0.9, 0.45)}) translate(0 -108)`, pic("coins_high")),
  coins_low: t => t < 0.9 ? at_(`translate(0 108) scale(1 ${1 - 0.53 * ease(t, 0.7, 0.2)}) translate(0 -108)`, pic("coins_high")) : pic("coins_low"),
  calendar(t) {   // the last page tears off and flies away
    const k = Math.min(1, Math.max(0, (t - 0.6) / 0.55));
    return pic("calendar") + (k < 1 ? at_(`translate(${150 * k * k} ${22 - 90 * k + 60 * k * k}) rotate(${14 + 50 * k}) scale(${0.84 - 0.2 * k})`, pic("calendar_page", `opacity="${1 - k * k}"`)) : "");
  },
  hourglass: t => at_(`rotate(${180 * ease(t, 0.6, 0.6)})`, pic("hourglass")),
  clock_face(t) {   // the hands are drawn here: an hour goes by
    const m = 360 * ease(t, 0.3, 1.6), hand = (a, r, w, c) => `<path d="M0 0V${-r}" transform="rotate(${a})" stroke="${c}" stroke-width="${w}" stroke-linecap="round"/>`;
    return pic("clock_face") + hand(270 + m / 12, 42, 9, INK) + hand(m, 64, 6, INK) + `<circle r="8" fill="${CORAL}"/>`;
  },
  coin: (t, g) => at_(`scale(${Math.abs(Math.cos(Math.PI * 4 * (1 - ease(t, 0.1, 1.1)))).toFixed(3)} 1)`, pic("coin") + face("coin", t, g.text)),
  wafer: t => at_(`rotate(${t * 14})`, pic("wafer")),
  scales: t => at_(`rotate(${5 * Math.sin(t * 2.2) * Math.max(0.3, 1 - t / 3)} 0 -20)`, pic("scales")),
  price_tag: (t, g) => at_(`translate(-94 40) rotate(${11 * Math.sin(t * 4.5) * Math.max(0.12, 1 - t / 1.8)}) translate(94 -40)`, pic("price_tag") + face("price_tag", t, g.text)),
  id_badge: t => at_(`translate(0 -145) rotate(${8 * Math.sin(t * 3.2) * Math.max(0.25, 1 - t / 3)}) translate(0 145)`, pic("id_badge")),
  robot_arm: t => at_(`translate(0 95) rotate(${3.5 * Math.sin(t * 2.4)}) translate(0 -95)`, pic("robot_arm")),
  megaphone: t => at_(`rotate(${t > 0.4 && t < 1.2 ? 3 * Math.sin(t * 50) : 0})`, pic("megaphone")) + [0, 1, 2].map(i => { const k = ((t - 0.4) * 1.6 + 1 - i / 3) % 1; return t < 0.4 ? "" : `<path d="M${92 + 46 * k} ${-20 - 34 * k}q${16 + 10 * k} ${20 + 34 * k} 0 ${40 + 68 * k}" transform="translate(0 -4)" fill="none" stroke="${CORAL}" stroke-width="6" stroke-linecap="round" opacity="${1 - k}"/>`; }).join(""),
  car: t => at_(`translate(${-330 * (1 - ease(t, 0.05, 0.75))} ${1.5 * Math.sin(t * 22)})`, pic("car")) + (t < 0.8 ? [0, 1, 2].map(i => `<path d="M${-190 - i * 14} ${-10 + i * 26}h-70" stroke="${DIM}" stroke-width="5" stroke-linecap="round" opacity="${1 - ease(t, 0.4, 0.4)}"/>`).join("") : ""),
  power_plug: t => at_(`translate(${-150 * (1 - ease(t, 0.1, 0.5)) + (t > 0.6 ? 5 * Math.sin((t - 0.6) * 30) * Math.max(0, 1 - (t - 0.6) / 0.3) : 0)} 0)`, pic("power_plug")),
  camera: t => pic("camera") + (Math.abs(t - 0.75) < 0.16 ? `<circle cx="0" cy="8" r="${50 + 260 * Math.abs(t - 0.75)}" fill="#fff" opacity="${0.9 - 5 * Math.abs(t - 0.75)}"/>` : ""),
  smart_glasses: t => pic("smart_glasses") + (t > 0.7 ? `<circle cx="-101" cy="-24" r="${5 + 9 * ((t * 1.2) % 1)}" fill="${CORAL}" opacity="${0.7 * (1 - (t * 1.2) % 1)}"/><circle cx="-101" cy="-24" r="5" fill="${CORAL}"/>` : ""),   // the recording light
};
// The props of the AI set. A film is four pictures: it runs once and stays on the last, or goes round.
const once = (name, t, at, each) => pic(`${name}_${1 + Math.min(3, Math.max(0, Math.floor((t - at) / each) + 1))}`), round = (name, t, each, order) => pic(`${name}_${order[Math.floor(t / each) % order.length]}`);
const shake = (t, at, by = 5) => t < at ? 0 : by * Math.sin((t - at) * 46) * Math.max(0, 1 - (t - at) / 0.4);
Object.assign(PROP_ACTS, {
  typing: t => round("typing", t, 0.28, [2, 3, 4, 1]),
  net: t => round("net", t, 0.34, [1, 2, 3, 4, 4, 4]),
  picture: t => once("picture", t, 0.5, 0.5),
  context: t => at_(`rotate(${shake(t, 1.5, 3)})`, once("context", t, 0.5, 0.5)),   // full at 1.5 s
  limit: t => at_(`translate(${shake(t, 1.2)} 0)`, once("limit", t, 0.4, 0.4)),   // in the red at 1.2 s
  launch: t => once("launch", t, 0.6, 0.4),   // bursts open at 1.0 s
  versus: t => at_(`rotate(${shake(t, 0.4, 6)})`, pic("versus")) + hits(t, 0.4, 0, 0, 112, 1),
  dizzy: t => at_(`rotate(${7 * Math.sin(t * 3)})`, pic("dizzy")),
  medal: t => at_(`translate(0 -110) rotate(${9 * Math.sin(t * 3.2) * Math.max(0.25, 1 - t / 3)}) translate(0 110)`, pic("medal")),
  bug: t => at_(`translate(${4 * Math.sin(t * 9)} ${46 - 60 * ease(t, 0.1, 1.6)}) rotate(${3 * Math.sin(t * 13)})`, pic("bug")),
  finish_flag: t => at_(`translate(-80 0) skewY(${(3 * Math.sin(t * 3.4)).toFixed(2)}) translate(80 0)`, pic("finish_flag")),
});
for (const f of ["flag_us", "flag_china", "flag_eu"]) PROP_ACTS[f] = t => at_(`translate(-94 0) skewY(${(3 * Math.sin(t * 3.4)).toFixed(2)}) scale(${(1 + 0.02 * Math.sin(t * 3.4 + 1)).toFixed(3)} 1) translate(94 0)`, pic(f));
const face = (name, t, text) => {
  const f = FACES[name], s = String(text || "");
  if (!f || !s) return "";
  const [x, y, w, h, lean = 0, color = INK] = f, size = Math.min(h * SIZE * 0.62, fit(s, 90, w * SIZE * 0.96)), cx = (x + w / 2 - 0.5) * SIZE, cy = (y + h / 2 - 0.5) * SIZE;
  return `<g transform="translate(${cx} ${cy}) rotate(${lean})" opacity="${ease(t, name === "calendar" ? 0.7 : 0.45, 0.3)}">${txt(0, size * 0.35, s, size, color)}</g>`;
};

// The one thing of a `solo` beat, large in the middle of the screen. With `hands` it goes from one hand to the other; the sleeves
// run off the screen's edges. 720 wide, as the screen.
const soloArt = (g, t) => {
  const act = PROP_ACTS[g.prop], thing = (act ? act(t, g) : at_(`translate(0 ${3 * Math.sin(t * 2.2)})`, pic(g.prop))) + face(g.prop, t, g.text), k = ease(t, 0.05, 0.2);
  if (!g.hands) return `<svg viewBox="0 0 720 520">${at_(`translate(360 260) scale(${(1.7 * (0.6 + 0.4 * hop(t, 0.05, 0.45))).toFixed(3)})`, `<g opacity="${k}">${thing}</g>`)}</svg>`;
  const give = ease(t, 0, 0.5), take = ease(t, 0.35, 0.5), pass = ease(t, 1, 0.8), bob = 4 * Math.sin(t * 2);
  const hand = (name, x) => `<image class="art_" decoding="sync" href="../../pipeline/kit/prop_hand_${name}.webp" x="${x}" y="${120 + bob}" width="430" height="430"/>`;
  return `<svg viewBox="0 0 720 520">${hand("give", -46 - 420 * (1 - give))}${hand("take", 336 + 420 * (1 - take))}` +
    at_(`translate(${-190 + 420 * give + 250 * pass} ${190 + bob - 46 * Math.sin(Math.PI * pass)}) rotate(${6 * Math.sin(Math.PI * pass)})`, `<g opacity="${k}">${thing}</g>`) + `</svg>`;
};

// The AIs (pipeline/kit/ai_*.webp): a mascot, a fighter (fight_) or a fighter's face (face_), each with its brand's logo. None is ever
// mirrored, since that would turn the logo round. clip.html stands them on the panel, over the picture's lower edge.
const keyOf = who => who.toLowerCase().replace(/ /g, "");
// the logo again, on white beside the name: the one on a fighter's forehead is too small for a phone
const logo = (who, cx, cy, r) => `<circle cx="${cx}" cy="${cy}" r="${r}" fill="#fff" stroke="${HAIR}" stroke-width="2"/><image class="art_" decoding="sync" href="../../pipeline/kit/logo_${keyOf(who)}.webp" x="${cx - r * 0.64}" y="${cy - r * 0.64}" width="${r * 1.28}" height="${r * 1.28}"/>`;
const castOf = g => (g.type === "ai" ? [["", g]] : g.type === "versus" ? [["left", g.a], ["right", g.b]] : []).map(([side, c]) =>
  ({ cls: `ai ${c.pose.split("_")[0]} ${side}`, wave: c.pose === "hello" && keyOf(c.who), src: `../../pipeline/kit/ai_${keyOf(c.who)}_${c.pose}.webp` }));
// A mascot saying hello waves. Its own picture does it, so the face and the logo never change: the raised hand is cut out along this line
// and turns about the wrist. Points are x and y in percent of the picture; the last three run across the arm and out; then the wrist.
const WAVES = {
  claude: [[0, 42, 14.5, 43.5, 15.7, 47, 15.7, 51.2, 20, 54, 12.5, 61.5, 0, 61.5], 18, 55.5],
  chatgpt: [[0, 35.5, 14, 36.4, 16.6, 38.4, 18, 40.2, 18.4, 44.4, 21, 46.4, 11.5, 54.5, 0, 54], 18.5, 48.5],
  gemini: [[0, 42, 12, 44, 15.2, 45.7, 16, 50.8, 20.5, 53.4, 12.5, 61.5, 0, 61], 18.5, 55],
  grok: [[0, 40.6, 12, 40.6, 15.5, 42, 17, 45, 17.6, 48.6, 22, 51.6, 13.5, 60, 0, 59], 20, 53.3],
  antigravity: [[0, 44, 15, 44.8, 17.3, 47, 18.4, 51.4, 19.6, 52.8, 9.8, 60, 0, 60], 16.5, 54.5],
  copilot: [[0, 38, 16, 39, 19.4, 43, 19.4, 48.4, 20.2, 49.8, 10.5, 57, 0, 56], 17.5, 51.5],
  cursor: [[0, 40, 14, 41, 17.6, 45, 17.6, 51.4, 19.6, 53.4, 11.5, 61.5, 0, 61], 17.5, 55.2],
  deepseek: [[0, 41, 11, 41.5, 19, 48.6, 22.5, 51.8, 13.5, 63, 0, 62], 20.5, 54],
  perplexity: [[0, 28, 12, 28, 19.5, 33.5, 25, 43, 30, 49.4, 30, 71, 0, 71], 29.5, 52.5],
  metaai: [[0, 40.5, 13, 41, 17.6, 43, 19, 46, 19, 49.8, 22.8, 52.6, 14.5, 60.5, 0, 60], 20.5, 54.3],
  qwen: [[0, 34, 9, 34, 17.6, 36.5, 19.2, 40, 19, 44.4, 21.6, 46.6, 10.8, 55.5, 0, 55], 18.5, 48.6],
  kimi: [[0, 44.5, 14, 45, 19, 46.5, 20.2, 50, 20.2, 52.6, 23.6, 55.2, 14, 62.5, 0, 62], 21.3, 57],
  mistral: [[0, 39, 9, 40.5, 12.3, 42, 14.6, 43.4, 16.2, 46.6, 20.7, 49.4, 13, 60, 0, 59], 18.8, 51.6],
};
const dots = p => p.reduce((s, v, i) => s + (i % 2 ? ` ${v}%` : `${i ? "," : ""}${v}%`), "");
const waveCut = who => {   // the body keeps a little of the arm under the hand, so the joint never opens
  const p = WAVES[who][0], n = p.length, body = p.map((v, i) => i >= n - 6 && i < n - 2 ? v - (i < n - 4 ? 0.7 : 2.4) : v);
  return { hand: `polygon(${dots(p)})`, body: `polygon(evenodd,0% 0%,100% 0%,100% 100%,0% 100%,0% 0%,${dots(body)},${dots(body.slice(0, 2))},0% 0%)` };
};
const waveMove = (who, t) => {   // two swings, a rest, and again
  const u = ((t - 0.5) % 2.6 + 2.6) % 2.6, on = t < 0.5 ? 0 : ease(u, 0, 0.2) * (1 - ease(u, 1.35, 0.3)), [, x, y] = WAVES[who];
  return `translate(${x - 50}%,${y - 100}%) rotate(${((who === "perplexity" ? 5 : 9) * on * Math.sin(u * 9)).toFixed(2)}deg) translate(${50 - x}%,${100 - y}%)`;
};
const STATES = { done: "Done", now: "Now", next: "Next", stopped: "Stopped" };
const LEVELS = ["claimed", "reported", "confirmed"];

Object.assign(GRAPHICS, {
  // 2 to 4 figures side by side, lengths to scale from zero; `hot` is the one the line is about
  bars(g, t) {
    const n = g.rows.length, h = 252 / n, most = Math.max(...g.rows.map(r => amount(r.value))), size = n > 3 ? 26 : 32;
    const lab = Math.min(210, Math.max(...g.rows.map(r => r.label.length)) * 13.5 + 6), x0 = 28 + lab + 12;
    const room = 612 - x0 - Math.max(...g.rows.map(r => r.value.length)) * size * 0.62 - 12;
    return `<path d="M${x0} 14V238" stroke="${DIM}" stroke-width="3"/>` + g.rows.map((r, i) => {
      const k = ease(t, partAt(g, i, 0.2, 0.45), 0.8), y = h * (i + 0.5), w = room * amount(r.value) / most, hot = i === (g.hot ?? n - 1), thick = Math.min(46, h * 0.5);
      return `<g opacity="${seen(g, Math.min(1, k * 3))}">` + txt(x0 - 14, y + 8, r.label, fit(r.label, 23, lab), INK, "end") +
        `<rect x="${x0}" y="${y - thick / 2}" width="${Math.max(2, w * k)}" height="${thick}" rx="4" fill="${hot ? LIME : "#c9c1b0"}"/><rect x="${x0}" y="${y - thick / 2}" width="4" height="${thick}" fill="${hot ? LIME : "#c9c1b0"}"/>` +
        txt(x0 + w * k + 12, y + size * 0.35, r.value, size, INK, "start", k) + `</g>`;
    }).join("");
  },
  // a part of a whole: "1 in 5" as people, "74%" as squares out of 100
  share(g, t) {
    const of = String(g.value).match(/(\d+) in (\d+)/);
    if (of) {
      const n = Number(of[2]), lit = Number(of[1]), size = Math.min(96, 560 / n), left = 320 - n * size / 2;
      return Array.from({ length: n }, (_, i) => {
        const k = ease(t, 0.1 + i * 0.07, 0.35), on = i < lit ? ease(t, 0.8 + i * 0.12, 0.3) : 0, cx = left + size * (i + 0.5);
        return `<g opacity="${k}" transform="translate(${cx} ${84 - 10 * Math.sin(Math.PI * on)}) scale(${size / 100})"><circle cy="-34" r="20" fill="${on ? LIME : HAIR}" stroke="${on ? INK : "#b9b2a3"}" stroke-width="4"/><path d="M-34 52c0-36 16-50 34-50s34 14 34 50Z" fill="${on ? LIME : HAIR}" stroke="${on ? INK : "#b9b2a3"}" stroke-width="4" stroke-linejoin="round"/></g>`;
      }).join("") + txt(320, 188, g.value, 44, INK, "middle", ease(t, 0.9, 0.4)) + txt(320, 228, g.label, fit(g.label, 27, 600), INK, "middle", ease(t, 0.9, 0.4));
    }
    const pct = Math.min(100, amount(g.value)), k = ease(t, 0.2, 1.3), full = pct * k;
    const cells = Array.from({ length: 100 }, (_, i) => {
      const x = 392 + (i % 10) * 22.4, y = 15 + Math.floor(i / 10) * 22.4, part = Math.min(1, Math.max(0, full - i));
      return `<rect x="${x}" y="${y}" width="19" height="19" rx="3" fill="${HAIR}"/>` + (part ? `<rect x="${x}" y="${y}" width="${19 * part}" height="19" rx="3" fill="${LIME}" stroke="${INK}" stroke-width="${part === 1 ? 1.5 : 0}"/>` : "");
    }).join("");
    return cells + txt(28, 112, g.value, fit(g.value, 88, 340), INK, "start", ease(t, 0.1, 0.4)) + txt(28, 160, g.label, fit(g.label, 29, 340), INK, "start", ease(t, 0.4, 0.4)) +
      (g.rest ? `<rect x="28" y="188" width="19" height="19" rx="3" fill="${HAIR}" opacity="${ease(t, 1.2, 0.4)}"/>` + txt(56, 205, g.rest, fit(g.rest, 22, 310), DIM, "start", ease(t, 1.2, 0.4)) : "");
  },
  // where a bill, a lawsuit or a product stands: done, now, next or stopped
  stages(g, t) {
    const n = g.stages.length, gap = 640 / n, X = i => gap * (i + 0.5);
    return g.stages.map((s, i) => {
      const at = partAt(g, i, 0.15, 0.5), k = ease(t, at, 0.4), next = s.state === "next", now = s.state === "now", stop = s.state === "stopped";
      const after = g.stages[i + 1], a = X(i) + 46, b = X(i + 1) - 46, reach = after ? ease(t, partAt(g, i + 1, 0.15, 0.5) - 0.25, 0.4) : 0;
      const line = !after ? "" : `<path d="M${a} 78H${b}" stroke="${HAIR}" stroke-width="8"/>` + (after.state === "next"
        ? `<path d="M${a} 78H${a + (b - a) * reach}" stroke="${DIM}" stroke-width="4" stroke-dasharray="9 9"/>` : `<path d="M${a} 78H${a + (b - a) * reach}" stroke="${INK}" stroke-width="8"/>`);
      const ring = now ? `<circle r="${40 + 12 * ((t * 0.9) % 1)}" fill="none" stroke="${CORAL}" stroke-width="4" opacity="${k * (1 - (t * 0.9) % 1)}"/>` : "";
      const mark = next ? `<path d="M-12 0h.1M0 0h.1M12 0h.1" stroke="${DIM}" stroke-width="7" stroke-linecap="round"/>` : now ? `<circle r="11" fill="${INK}"/>`
        : stop ? `<path d="M-13-13 13 13M13-13-13 13" stroke="${LIME}" stroke-width="7" stroke-linecap="round"/>` : `<path d="M-15 1-4 12 16-11" fill="none" stroke="${INK}" stroke-width="7" stroke-linecap="round" stroke-linejoin="round" pathLength="100" stroke-dasharray="${100 * ease(t, at + 0.2, 0.3)} 100"/>`;
      return line + `<g opacity="${seen(g, k)}"><g transform="translate(${X(i)} 78) scale(${0.6 + 0.4 * k})">${ring}<circle r="36" fill="${next ? "#fbf8f2" : now ? CORAL : stop ? INK : LIME}" stroke="${next ? DIM : INK}" stroke-width="4" ${next ? 'stroke-dasharray="8 8"' : ""}/>${mark}</g>` +
        txt(X(i), 164, s.label, fit(s.label, 28, gap - 14)) + `<rect x="${X(i) - 46}" y="184" width="92" height="32" rx="4" fill="${now ? CORAL : next ? "none" : stop ? INK : HAIR}"/>` + txt(X(i), 207, STATES[s.state], 20, stop ? "#f5f1e8" : next ? DIM : INK) + `</g>`;
    }).join("");
  },
  // pins on a dotted world; with `link`, lines run from the first place to the others. It closes in when the pins are near each other
  map(g, t) {
    const pins = g.places.map(p => [mapX(PLACES[p][0]), mapY(PLACES[p][1])]), xs = pins.map(p => p[0]), ys = pins.map(p => p[1]);
    const near = Math.min(2.6, 460 / Math.max(1, Math.max(...xs) - Math.min(...xs)), 150 / Math.max(1, Math.max(...ys) - Math.min(...ys)));
    const z = 1 + (Math.max(1, near) - 1) * ease(t, 0.3, 1.2), cx = (Math.max(...xs) + Math.min(...xs)) / 2, cy = (Math.max(...ys) + Math.min(...ys)) / 2;
    const keep = (v, size) => Math.min(0, Math.max(size - size * z, v));   // the world's edge never comes into the panel
    const ox = keep(320 - cx * z, 640), oy = keep(120 - cy * z, 252), at = pins.map(([x, y]) => [x * z + ox, y * z + oy]);
    const used = [], label = at.map(([x, y], i) => {   // the first free side of its pin
      const w = g.places[i].length * 13 + 10, spots = [[x, y + 36], [x, y - 24], [x + 20 + w / 2, y + 8], [x - 20 - w / 2, y + 8]];
      const box = ([a, b]) => [a - w / 2, b - 21, a + w / 2, b + 6], ok = b => b[0] > 4 && b[2] < 636 && b[1] > 4 && b[3] < 248 &&
        used.every(u => b[2] < u[0] || b[0] > u[2] || b[3] < u[1] || b[1] > u[3]) && at.every(([p, q], j) => j === i || p < b[0] - 9 || p > b[2] + 9 || q < b[1] - 9 || q > b[3] + 9);
      const s = spots.find(p => ok(box(p))) || spots[0];
      used.push(box(s));
      return s;
    });
    const arcs = g.link ? at.slice(1).map(([x, y], i) => {
      const [a, b] = at[0], k = ease(t, partAt(g, i + 1, 0.9, 0.45) - 0.3, 0.7), up = Math.min(60, 18 + Math.hypot(x - a, y - b) * 0.2), d = `M${a} ${b}Q${(a + x) / 2} ${Math.min(b, y) - up} ${x} ${y}`;
      return `<path d="${d}" fill="none" stroke="${INK}" stroke-width="4" pathLength="100" stroke-dasharray="${100 * k} 100" stroke-linecap="butt"/>`;
    }).join("") : "";
    return `<g transform="translate(${ox} ${oy}) scale(${z})"><path d="${LAND_DOTS}" stroke="#c9c1b0" stroke-width="2.5" stroke-linecap="round"/></g>${arcs}` + at.map(([x, y], i) => {
      const from = partAt(g, i, 0.5, 0.45), k = ease(t, from, 0.35), hot = i === (g.hot ?? 0), ring = ((t - from) * 0.8 + 1) % 1;
      return `<g opacity="${seen(g, k)}"><circle cx="${x}" cy="${y}" r="${10 + 22 * ring}" fill="none" stroke="${hot ? CORAL : INK}" stroke-width="3" opacity="${k * (1 - ring) * 0.8}"/><circle cx="${x}" cy="${y}" r="${10 * k}" fill="${hot ? CORAL : LIME}" stroke="${INK}" stroke-width="3"/>` +
        `<text x="${label[i][0]}" y="${label[i][1]}" font-size="22" font-weight="700" text-anchor="middle" fill="${INK}" stroke="#fbf8f2" stroke-width="7" stroke-linejoin="round" paint-order="stroke">${xml(g.places[i])}</text></g>`;
    }).join("");
  },
  // 1 to 3 calendar pages that flip to their day; the last one is the day that matters unless `hot` says otherwise
  date(g, t) {
    const n = g.dates.length, one = n === 1, w = one ? 190 : 150, X = i => one ? 150 : 640 / n * (i + 0.5), top = one ? 30 : 24, tall = one ? 194 : 146;
    return g.dates.map((d, i) => {
      const at = partAt(g, i, 0.1, 0.6), hot = i === (g.hot ?? n - 1), k = ease(t, at, 0.25), turn = (t - at) / 0.16, x = X(i);
      const face = `<rect x="${x - w / 2}" y="${top}" width="${w}" height="${tall}" rx="8" fill="#fff" stroke="${INK}" stroke-width="4"/><path d="M${x - w / 2 + 2} ${top + 44}V${top + 10}q0-8 8-8H${x + w / 2 - 10}q8 0 8 8V${top + 44}Z" fill="${hot ? CORAL : HAIR}"/>` +
        `<path d="M${x - w / 4} ${top - 10}v16M${x + w / 4} ${top - 10}v16" stroke="${INK}" stroke-width="7" stroke-linecap="round"/>` + txt(x, top + 34, d.top, fit(d.top, 25, w - 20));
      const size = fit(d.big, one ? 96 : 72, w - 18), big = txt(x, top + 44 + (tall - 44) / 2 + size * 0.35, d.big, size, INK, "middle", turn > 2 ? 1 : 0);
      // three pages lift off before the day shows
      const flip = [0, 1, 2].map(p => { const f = turn - p; return f <= 0 ? `<rect x="${x - w / 2 + 2}" y="${top + 46}" width="${w - 4}" height="${tall - 48}" fill="#fff"/>` : f < 1 ? `<rect x="${x - w / 2 + 2}" y="${top + 46}" width="${w - 4}" height="${(tall - 48) * (1 - f)}" fill="#efe9dc" stroke="${INK}" stroke-width="2"/>` : ""; }).reverse().join("");
      const label = d.label || "", go = ease(t, at + 0.45, 0.35);
      const arrow = i < n - 1 ? `<path d="M${x + w / 2 + 12} 98H${X(i + 1) - w / 2 - 12}m-11-11 11 11-11 11" fill="none" stroke="${DIM}" stroke-width="4" opacity="${ease(t, partAt(g, i + 1, 0.1, 0.6) - 0.2, 0.3)}"/>` : "";
      return `<g opacity="${seen(g, k)}">${face}${big}${turn > -1 && turn < 3 ? flip : ""}</g>${arrow}` + (one ? txt(290, 122, label, fit(label, 38, 325), INK, "start", go) + txt(290, 164, d.note || "", fit(d.note || "", 25, 325), DIM, "start", go) : txt(x, 214, label, fit(label, 25, 640 / n - 14), INK, "middle", go));
    }).join("");
  },
  // attempts flying at a shield. `held` true: they bounce off; false: some get through
  guard(g, t) {
    const held = g.held !== false, hits = [0, 1, 2, 3, 4].map(i => {
      const run = (t - 0.3) * 0.9 - i * 0.37;   // the first arrow leaves as the shield goes up, and hits at 1.2 s
      if (run < 0) return "";
      const p = run % 1.85, lane = 66 + (i * 47) % 88, through = !held && i % 2 === 1, stop = through ? 484 : 336;
      const fly = Math.min(1, p / 0.8), x = 166 + (stop - 166) * fly, after = Math.max(0, p - 0.8) / 0.45;
      const y = lane + (102 - lane) * fly * 0.5 + (through ? 0 : 90 * after * after), back = through ? 0 : 74 * after, o = after ? Math.max(0, 1 - after) : Math.min(1, p * 6);
      return `<path transform="translate(${x - back} ${y}) rotate(${through ? 0 : 160 * after})" d="M-24 0H8M-2-10 10 0-2 10" fill="none" stroke="${CORAL}" stroke-width="6" stroke-linecap="round" stroke-linejoin="round" opacity="${o * ease(t, 0.35, 0.4)}"/>` +
        (after > 0 && after < 0.6 ? `<path d="M${stop + 6} ${y - 12}l12-12M${stop + 8} ${y}h16M${stop + 6} ${y + 12}l12 12" stroke="${INK}" stroke-width="4" stroke-linecap="round" opacity="${1 - after / 0.6}"/>` : "");
    }).join("");
    const k = ease(t, 0.1, 0.4), jolt = held ? 0 : 3 * Math.sin(t * 38) * ease(t, 1.3, 0.3) * Math.max(0, 1 - (t % 1.3) * 3);
    const box = (x, name, fill, s) => (drawn(name) ? "" : `<rect x="${x - 50}" y="52" width="100" height="100" rx="6" fill="${fill}"/>`) + icon(name, x, 102, 58, INK) + txt(x, 192, s, fit(s, 26, 230), INK);
    const up = ease(t, 0.2, 0.4), wall = `<g opacity="${up}" transform="translate(402 ${104 + 20 * (1 - up)})"><path d="M0-76 54-54V0c0 42-24 64-54 78-30-14-54-36-54-78v-54Z" fill="${held ? LIME : HAIR}" stroke="${INK}" stroke-width="5" stroke-linejoin="round"/>` +
      (held ? `<path d="M-24 0-6 20 26-18" fill="none" stroke="${INK}" stroke-width="9" stroke-linecap="round" stroke-linejoin="round"/>` : `<path d="M6-72-14-30 14-12-16 24 8 70" fill="none" stroke="${INK}" stroke-width="6" stroke-linejoin="round" pathLength="100" stroke-dasharray="${100 * ease(t, 0.9, 0.5)} 100"/>`) + `</g>`;
    return `<g opacity="${k}">${box(112, g.icon_a || "bug", HAIR, g.by)}<g transform="translate(${jolt} 0)">${box(546, g.icon_b || "server", held ? LIME : CORAL, g.what)}</g></g>${wall}${hits}` + txt(320, 236, g.note || (held ? "Blocked" : "Some got through"), 24, DIM, "middle", ease(t, 1, 0.4));
  },
  // a setting turned on or off, and what lights up or goes dark with it; `still` when it simply is that way, so nothing moves
  switch(g, t) {
    const off = g.to === "off", k = g.still ? 1 : ease(t, 0.8, 0.3), on = off ? 1 - k : k, items = g.items || [], x = items.length ? 150 : 320;
    const press = g.still ? 1 : 1 - 0.06 * Math.max(0, 1 - Math.abs(t - 0.85) / 0.12), go = ease(t, 0.15, 0.55), h = 200 / Math.max(1, items.length);
    return `<g transform="translate(${x} 96) scale(${press})"><rect x="-86" y="-46" width="172" height="92" rx="46" fill="${HAIR}" stroke="${INK}" stroke-width="5"/><rect x="-86" y="-46" width="172" height="92" rx="46" fill="${LIME}" stroke="${INK}" stroke-width="5" opacity="${on}"/>` +
      `<circle cx="${-40 + 80 * on}" r="34" fill="#fff" stroke="${INK}" stroke-width="5"/>` + txt(on > 0.5 ? -38 : 36, 10, on > 0.5 ? "ON" : "OFF", 26) + `</g>` + txt(x, 196, g.label, fit(g.label, 27, items.length ? 280 : 600)) +
      `<path transform="translate(${x + 90 - 50 * go} ${190 - 76 * go}) scale(1.6)" opacity="${g.still ? 0 : go * (1 - ease(t, 1.5, 0.4))}" d="M0 0V30L8 23 13 35 19 32 14 21H24Z" fill="${INK}" stroke="#fff" stroke-width="2"/>` +
      items.map((s, i) => {
        const d = ease(t, partAt(g, i, 1, 0.25), 0.3), lit = off ? 1 - d : d, y = 26 + h * (i + 0.5);
        return `<rect x="330" y="${y - 25}" width="282" height="50" rx="6" fill="${HAIR}"/><rect x="330" y="${y - 25}" width="282" height="50" rx="6" fill="${LIME}" opacity="${lit}"/>` + txt(350, y + 9, s, fit(s, 25, 215), lit > 0.5 ? INK : DIM, "start") + `<circle cx="588" cy="${y}" r="8" fill="${lit > 0.5 ? INK : "#b9b2a3"}"/>`;
      }).join("");
  },
  // one of the drawn things, doing what it does, beside a label and up to 3 short lines
  prop(g, t) {
    const k = ease(t, 0.1, 0.4), at = i => g.times ? g.times[i] : 1.1 + i * 0.5, act = PROP_ACTS[g.prop], n = (g.items || []).length;
    const body = act ? act(t, g) : at_(`translate(0 ${3 * Math.sin(t * 2.2)})`, pic(g.prop)), says = g.prop === "price_tag" || g.prop === "coin" ? "" : face(g.prop, t, g.text);
    return at_(`translate(500 126) scale(${(0.5 + 0.5 * hop(t, 0.05, 0.4)).toFixed(3)})`, `<g opacity="${ease(t, 0.05, 0.2)}">${body}${says}</g>`) +
      `<g opacity="${k}"><rect x="28" y="${n ? 30 : 88}" width="10" height="46" fill="${LIME}"/>` + txt(54, n ? 66 : 124, g.label, fit(g.label, 40, 320), INK, "start") + `</g>` + (g.items || []).map((s, i) => {
        const j = ease(t, at(i), 0.35), y = 116 + i * 38;
        return `<g opacity="${seen(g, j)}" transform="translate(${-20 * (1 - j)} 0)"><rect x="28" y="${y - 16}" width="14" height="14" fill="${CORAL}"/>` + txt(54, y, s, fit(s, 25, 320), INK, "start") + `</g>`;
      }).join("");
  },
  // 3 to 5 cards on a belt: each comes to the middle as it is named
  cards(g, t) {
    const n = g.cards.length, w = 184, step = w + 22, on = i => ease(t, partAt(g, i, 0.3, 0.75) - (i ? 0.2 : 0), 0.45), at = g.cards.reduce((s, _, i) => s + (i ? on(i) : 0), 0);
    return g.cards.map((c, i) => {
      const far = Math.min(1, Math.abs(i - at)), lit = 1 - far, k = on(i), x = 320 + (i - at) * step + 260 * (1 - ease(t, 0.02 * i, 0.4));
      return at_(`translate(${x.toFixed(1)} 122) scale(${(0.88 + 0.14 * lit).toFixed(3)})`, `<g opacity="${0.35 + 0.65 * Math.max(k, lit)}"><rect x="${-w / 2}" y="-104" width="${w}" height="208" rx="14" fill="#fff" stroke="${INK}" stroke-width="4"/>` +
        `<rect x="${-w / 2 + 2}" y="-102" width="${w - 4}" height="132" rx="12" fill="${HAIR}"/><rect x="${-w / 2 + 2}" y="-102" width="${w - 4}" height="132" rx="12" fill="${LIME}" opacity="${lit}"/>` + icon(c.icon, 0, -36, drawn(c.icon) ? 58 : 76, INK) + txt(0, 76, c.label, fit(c.label, 26, w - 16)) + `</g>`);
    }).join("");
  },
  // 2 to 4 stops on a dotted road; the marker walks to each as it is named
  path(g, t) {
    const n = g.stops.length, X = i => 640 / n * (i + 0.5), Y = i => i % 2 ? 122 : 66, on = i => ease(t, partAt(g, i, 0.3, 0.8) - (i ? 0.4 : 0), 0.5);
    const at = g.stops.reduce((s, _, i) => s + (i ? on(i) : 0), 0), y = p => { const i = Math.min(n - 2, Math.floor(p)), f = p - i; return Y(i) + (Y(i + 1) - Y(i)) * (1 - Math.cos(Math.PI * f)) / 2; };
    const road = Array.from({ length: (n - 1) * 14 + 1 }, (_, j) => { const p = j / 14, past = p <= at + 0.01; return `<circle cx="${X(p)}" cy="${y(p)}" r="${past ? 5 : 4}" fill="${past ? INK : "#c9c1b0"}"/>`; }).join("");
    return `<g opacity="${ease(t, 0, 0.3)}">${road}</g>` + g.stops.map((s, i) => {
      const k = on(i), hot = Math.abs(at - i) < 0.5;
      return `<g opacity="${0.35 + 0.65 * k}">` + at_(`translate(${X(i)} ${Y(i)}) scale(${(0.86 + 0.14 * hop(t, partAt(g, i, 0.3, 0.8), 0.4)).toFixed(3)})`, `<circle r="42" fill="${k > 0.5 ? hot ? CORAL : LIME : "#fbf8f2"}" stroke="${INK}" stroke-width="4"/>` + icon(s.icon, 0, 0, 46, INK)) + txt(X(i), Y(i) + 80, s.label, fit(s.label, 26, 640 / n - 10)) + `</g>`;
    }).join("") + (at % 1 > 0.02 && at % 1 < 0.98 ? `<circle cx="${X(at)}" cy="${y(at)}" r="13" fill="${CORAL}" stroke="${INK}" stroke-width="4"/>` : "");
  },
  // a pointer comes in, presses the button at 1.0 s, and what follows drops out of it. A plain drawn button, never a real app's
  click(g, t) {
    const go = ease(t, 0.25, 0.65), down = Math.max(0, 1 - Math.abs(t - 1) / 0.12), done = t >= 1, w = Math.min(560, Math.max(260, g.label.length * 22 + 90)), k = ease(t, 1.15, 0.4), ring = (t - 1) / 0.5;
    return at_(`translate(320 74) scale(${(0.96 + 0.04 * ease(t, 0, 0.3) - 0.05 * down).toFixed(3)})`, `<g opacity="${ease(t, 0, 0.3)}"><rect x="${-w / 2}" y="-39" width="${w}" height="86" rx="43" fill="${INK}"/><rect x="${-w / 2}" y="${-43 + 6 * down}" width="${w}" height="82" rx="41" fill="${done ? LIME : "#fff"}" stroke="${INK}" stroke-width="4"/>` + txt(0, 9 + 6 * down, g.label, fit(g.label, 34, w - 60)) + `</g>`) +
      (ring > 0 && ring < 1 ? `<circle cx="${320 + w * 0.3}" cy="84" r="${14 + 46 * ring}" fill="none" stroke="${CORAL}" stroke-width="5" opacity="${1 - ring}"/>` : "") +
      `<g opacity="${k}"><path d="M320 ${128 + 10 * k}v24m-11-10 11 11 11-11" fill="none" stroke="${INK}" stroke-width="5" stroke-linecap="round" stroke-linejoin="round"/>` + at_(`translate(0 ${-18 * (1 - k)})`, txt(320, 206, g.then, fit(g.then, 36, 590))) + `</g>` +
      `<path transform="translate(${320 + w * 0.3 + 230 * (1 - go)} ${82 + 130 * (1 - go)}) scale(${2.3 - 0.25 * down})" opacity="${go}" d="M0 0V30L8 23 13 35 19 32 14 21H24Z" fill="${INK}" stroke="#fff" stroke-width="2" stroke-linejoin="round"/>`;
  },
  // 2 to 4 things, each with its own icon: rows, or two by two when there are four
  icons(g, t) {
    const n = g.lines.length, two = n === 4, h = two ? 126 : 252 / n;
    return g.lines.map((c, i) => {
      const from = partAt(g, i, 0.2, 0.55), k = ease(t, from, 0.35), x = two ? 26 + (i % 2) * 312 : 40, y = two ? h * (Math.floor(i / 2) + 0.5) : h * (i + 0.5), s = Math.min(76, h - 12), room = two ? 210 : 470;
      return `<g opacity="${seen(g, k)}" transform="translate(${(-24 * (1 - k)).toFixed(1)} 0)">` + at_(`translate(${x + s / 2} ${y}) scale(${(0.8 + 0.2 * hop(t, from, 0.4)).toFixed(3)})`, `<rect x="${-s / 2}" y="${-s / 2}" width="${s}" height="${s}" rx="12" fill="${k > 0.5 ? LIME : HAIR}"/>` + icon(c.icon, 0, 0, s * 0.62, INK)) + txt(x + s + 20, y + 11, c.label, fit(c.label, two ? 27 : 34, room), INK, "start") + `</g>`;
    }).join("");
  },
  // a phone, and 2 to 4 things that come out of it
  apps(g, t) {
    const spots = [[116, 54], [524, 54], [116, 158], [524, 158]], n = g.cards.length, spot = i => n === 2 ? [spots[i][0], 106] : spots[i];
    return g.cards.map((c, i) => {
      const from = partAt(g, i, 0.6, 0.45), k = ease(t, from, 0.45), [x, y] = spot(i), cx = 320 + (x - 320) * k, cy = 126 + (y - 126) * k + 3 * Math.sin(t * 2 + i * 1.7) * k, side = x < 320 ? 1 : -1;
      return `<g opacity="${k}"><path d="M${cx + side * 106} ${cy}L${320 - side * 50} ${126 + (y - 126) * 0.4}" stroke="${INK}" stroke-width="4" stroke-linecap="round" stroke-dasharray="0.1 11"/>` + at_(`translate(${cx.toFixed(1)} ${cy.toFixed(1)}) scale(${(0.5 + 0.5 * hop(t, from, 0.45)).toFixed(3)})`, `<rect x="-106" y="-44" width="212" height="88" rx="14" fill="#fff" stroke="${INK}" stroke-width="4"/><rect x="-96" y="-28" width="56" height="56" rx="10" fill="${LIME}"/>` + icon(c.icon, -68, 0, 36, INK) + rows(c.label, 8).map((r, j, all) => txt(-30, 9 + (j - (all.length - 1) / 2) * 27, r, fit(r, 25, 130), INK, "start")).join("")) + `</g>`;
    }).join("") + at_(`translate(320 126) scale(${(0.6 + 0.4 * hop(t, 0.05, 0.4)).toFixed(3)})`, pic("phone_blank") + face("phone_blank", t, g.text));
  },
  // words on the left, as beside a drawn person, and the brand under them
  ai(g, t) { return GRAPHICS.character({ ...g, person: g.who, x: 72 }, t) + `<g opacity="${ease(t, 0.1, 0.4)}">${logo(g.who, 46, 226, 19)}</g>`; },
  // two AIs face the viewer on their name plates and the badge lands between them; lime is under the one the story puts ahead
  versus(g, t) {
    const plate = (x, c, side) => { const k = ease(t, 0.1, 0.4), s = c.label || c.who; return `<g opacity="${k}"><rect x="${x}" y="180" width="284" height="44" rx="6" fill="${g.lead === side ? LIME : HAIR}"/>` + logo(c.who, x + 24, 202, 18) + txt(x + 161, 211, s, fit(s, 28, 224)) + `</g>`; };
    return plate(12, g.a, "a") + plate(344, g.b, "b") + at_(`translate(320 96) rotate(${shake(t, 0.45, 6)}) scale(${(0.62 * hop(t, 0.3, 0.3)).toFixed(3)})`, pic("versus", "", 200) + hits(t, 0.45, 0, 0, 82, 1));
  },
  // who says it, and how sure it is: the claim itself, a news report, or confirmed
  claim(g, t) {
    const alleged = g.level === "alleged", at = alleged ? 0 : LEVELS.indexOf(g.level), k = ease(t, 0.7, 0.6), w = 188, X = i => 28 + i * (w + 10);
    const names = [alleged ? "Alleged" : "Claimed", "Reported", "Confirmed"], head = X(0) + w / 2 + (X(at) - X(0)) * k;
    return `<g opacity="${ease(t, 0.05, 0.35)}"><rect x="28" y="22" width="64" height="64" rx="6" fill="${LIME}"/>` + icon(g.icon_a || "mic", 60, 54, 40, INK) + txt(110, 46, g.who, fit(g.who, 23, 500), DIM, "start") + txt(110, 82, g.says, fit(g.says, 32, 500), INK, "start") + `</g>` +
      names.map((s, i) => {
        const lit = i === at ? k : 0, past = i < at;
        return `<rect x="${X(i)}" y="146" width="${w}" height="50" rx="6" fill="${past ? "#c9c1b0" : HAIR}" opacity="${past || i === at ? 1 : 0.55}"/><rect x="${X(i)}" y="146" width="${w}" height="50" rx="6" fill="${at === 2 ? LIME : CORAL}" opacity="${lit}"/>` + txt(X(i) + w / 2, 180, s, 25, INK, "middle", past || i === at ? 1 : 0.4);
      }).join("") + `<path d="M${head - 15} 116h30l-15 20Z" fill="${INK}" opacity="${ease(t, 0.5, 0.2)}"/>` + txt(320, 230, g.note || (at === 2 ? "On the record" : at === 1 ? "News reports, not yet confirmed" : alleged ? "Not proven" : "Their own word, not verified"), 21, DIM, "middle", ease(t, 1.2, 0.4));
  },
});

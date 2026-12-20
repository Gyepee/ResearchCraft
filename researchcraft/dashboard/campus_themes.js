// 연구단지 배경 테마(ResearchCraft에서 더함). 규격: researchcraft/docs/contract_campus_map.md 「배경 테마」.
// campus_art.js(실험실 원본 그림)는 고치지 않는다. 잔디밭은 원본의 나무·건물·불꽃을 그대로 쓰고 배치만 새로 한다.
// 우주 정거장은 새로 그린 픽셀 그림이다(짙은 윤곽선·평면 색·밝은 하이라이트 한 칸). 연구동은 여기서도 빌딩이다.

const MAP_THEMES = {lawn: '잔디밭', station: '우주 정거장'};
const COLUMN_X = [230, 720, 1210];
const GAP_X = [475, 965];            // 연구동 열 사이 틈의 가운데

// ---------- 공통: 길과 장식 자리 ----------
function campusRows(place) {
  return [...new Set(Object.values(place).map(p => p.y))].sort((a, b) => a - b);
}
function campusHeight(place) {
  const rows = campusRows(place);
  return (rows.length ? rows[rows.length - 1] : 110) + 150;
}
// 길은 관계가 있는 두 연구동만 잇는다. 길과 연결선은 같은 경로(campusRoute)를 따른다.
// 이웃한 두 연구동은 곧게 잇고, 그 밖에는 연구동 사이 빈 틈(열 사이·행 사이)으로만 돌아가므로
// 길이 다른 연구동 밑을 지나지 않는다. 길은 연구동 가운데에서 시작해 패널 밑으로 들어간다.
const COLUMN_GAP = 245, ROW_STEP = 240;          // 행 사이 틈 80px(패널 160 + 틈)
const gapBelow = y => y + (ROW_STEP + 20) / 2, gapAbove = y => y - (ROW_STEP - 20) / 2;
function campusRoute(a, b) {
  const dx = Math.round((b.x - a.x) / (COLUMN_GAP * 2)), dy = Math.round((b.y - a.y) / ROW_STEP);
  if ((dy === 0 && Math.abs(dx) === 1) || (dx === 0 && Math.abs(dy) === 1)) return [[a.x, a.y], [b.x, b.y]];
  const gx = dx > 0 ? a.x + COLUMN_GAP : dx < 0 ? a.x - COLUMN_GAP : a.x < COLUMN_X[2] ? a.x + COLUMN_GAP : a.x - COLUMN_GAP;
  if (Math.abs(dx) === 1 && Math.abs(dy) === 1) return [[a.x, a.y], [gx, a.y], [gx, b.y], [b.x, b.y]];
  const gy = dy < 0 ? gapBelow(b.y) : gapAbove(b.y);      // b 쪽 행 사이 틈(같은 행이면 위쪽 틈)
  return [[a.x, a.y], [gx, a.y], [gx, gy], [b.x, gy], [b.x, b.y]];
}
const routePath = points => points.map(([x, y], i) => `${i ? 'L' : 'M'}${x} ${y}`).join('');
// 길을 낼 관계: status가 없거나 confirmed. proposed(확인 전)는 길도 선도 내지 않는다.
const confirmedRelations = relations => (relations || []).filter(r => (r.status || 'confirmed') === 'confirmed');
function campusLinks(place, relations) {
  const seen = new Set();
  return confirmedRelations(relations).filter(r => place[r.from] && place[r.to] && r.from !== r.to).map(r => {
    const key = [r.from, r.to].sort().join('|');
    if (seen.has(key)) return null;
    seen.add(key);
    return {path: routePath(campusRoute(place[r.from], place[r.to]))};
  }).filter(Boolean);
}
// 장식 자리: 연구동 패널·길·연결선 이름표를 피한 곳. 같은 배치면 늘 같은 자리(무작위 없음).
function sceneSpots(place) {
  const rows = campusRows(place), taken = new Set(Object.values(place).map(p => `${p.x},${p.y}`));
  const spots = [];
  rows.forEach((y, r) => {
    spots.push([42, y - 34, 0], [44, y + 58, 1], [1398, y - 30, 2], [1400, y + 60, 3]);
    GAP_X.forEach((x, g) => {
      if ((r + g) % 2 === 0) spots.push([x - 64, y - 46, 4], [x + 66, y + 62, 5]);
      else spots.push([x + 64, y - 44, 6], [x - 62, y + 60, 7]);
    });
    COLUMN_X.forEach(x => {             // 빈 자리는 작은 공원(정거장에서는 작은 광장)
      if (taken.has(`${x},${y}`)) return;
      // 가운데 십자(연결선이 지나갈 수 있는 자리)는 비운다
      spots.push([x - 110, y - 40, 8], [x - 50, y - 52, 9], [x + 60, y - 46, 10], [x + 115, y - 20, 11],
                 [x - 120, y + 62, 12], [x + 120, y + 66, 13], ['park', x, y]);
    });
  });
  return spots;
}

// ---------- 잔디밭 ----------
const lawnTree = (x, y) => `<g transform="translate(${x},${y})" class="landscape-tree"><ellipse cx="0" cy="16" rx="16" ry="5" fill="#c7d7b7"/><path d="M-3 0H3V17H-3Z" fill="#9e8262"/><path d="M-13 -19H-7V-26H7V-19H14V-5H7V2H-7V-5H-13Z" fill="#89af79"/><path d="M-8 -18H-3V-22H6V-17H10V-9H2V-5H-8Z" fill="#a2c38e"/></g>`;
const lawnBench = (x, y) => `<path transform="translate(${x - 32},${y})" d="M0 0h64v6H0zm9 7h5v9h-5zm42 0h5v9h-5z" fill="#b0a186"/>`;
const lawnPond = (x, y) => `<g transform="translate(${x},${y})" shape-rendering="crispEdges"><path d="M-36 -10H-24V-16H24V-10H36V10H24V16H-24V10H-36Z" fill="#9cc5c9"/><path d="M-20 -8H4V-4H-20Z" fill="#d6ecec" opacity=".8"/></g>`;
function lawnScene(place, height, relations) {
  const deco = sceneSpots(place).map(s => s[0] === 'park' ? lawnPond(s[1] - 70, s[2] + 48) + lawnBench(s[1] + 62, s[2] + 64) : lawnTree(s[0], s[1])).join('');
  return `<g aria-hidden="true"><rect width="1440" height="${height}" fill="#e6edda"/><rect width="1440" height="${height}" fill="url(#pixel-grass)"/>${campusRoads(campusLinks(place, relations))}${deco}</g>`;
}

// ---------- 우주 정거장 ----------
// 연구동은 우주 정거장에서도 빌딩이다: 원본 아이소메트릭 빌딩과 같은 모양·크기에 금속 벽, 빛나는 창, 짙은 윤곽선,
// 지붕의 안테나와 접시 안테나를 더했다. 아래 STATION_ALIEN 등은 글자 하나 = 한 칸인 픽셀 지도.
function stationBuilding(color) {
  const P = 2.3, X0 = -133, Y0 = -64, H = 13, line = '#1b2238', wallL = '#dde3ee', wallR = '#a9b4c8', glass = '#7fe3ff', glassDark = '#45bfe6', sill = '#e9fbff', door = '#2a3456', band = color;
  const r = (c, row, h, f, o) => `<rect x="${X0 + c * P}" y="${Y0 + row * P}" width="${P}" height="${h * P}" fill="${f}"${o ? ` opacity="${o}"` : ''}/>`;
  const winL = [2, 3, 6, 7, 10, 11], winR = [4, 5, 8, 9, 12, 13], doorR = [8, 9];
  let g = '';
  for (let c = 0; c < 32; c++) {
    const left = c < 16, k = left ? c >> 1 : (31 - c) >> 1, edge = c === 0 || c === 31;
    const top = 7 - k, face = 9 + k, wx = left ? c : c - 16;
    g += r(c, top - 1, 1, line) + r(c, top, face - top, color);                       // 지붕 윤곽·지붕(부처 색)
    if (c > 1 && c < 30) g += r(c, top + 1, face - top - 2, '#ffffff', '.25');
    g += r(c, face - 1, 1, line) + r(c, face, H, edge ? line : left ? wallL : wallR) + r(c, face + H, 1, line);
    if (edge) continue;
    g += r(c, face + 6, 1, band, '.85');                                              // 벽 띠(부처 색)
    const wins = left ? winL : winR, g1 = left ? glass : glassDark;
    if (wins.includes(wx)) { g += r(c, face + 2, 3, g1) + r(c, face + 2, 1, sill, '.9'); if (!(!left && doorR.includes(wx))) g += r(c, face + 8, 3, g1) + r(c, face + 8, 1, sill, '.9'); }
    if (!left && doorR.includes(wx)) g += r(c, face + 8, H - 8, door);
  }
  // 지붕 위: 안테나(노란 신호등)와 작은 접시 안테나
  g += `<rect x="-98.6" y="-74" width="4.6" height="10" fill="${line}"/><rect x="-97.4" y="-72" width="2.3" height="8" fill="#aab4c6"/><rect x="-100.9" y="-80" width="9.2" height="7" fill="${line}"/><rect x="-98.6" y="-78" width="4.6" height="3" fill="#ffd84d"/>`;
  g += `<g transform="translate(-118,-58)"><path d="M-9 -9H-5V-5H-1V-1H3V3H-9Z" fill="${line}"/><path d="M-7 -7H-5V-3H-1V1H-7Z" fill="#e3e8f1"/><rect x="-2" y="-8" width="3" height="3" fill="#ffd84d"/></g>`;
  return `<g class="building-pixel station-building" shape-rendering="crispEdges" aria-hidden="true">${g}</g>`;
}
const STATION_ALIEN = [          // 둥근 몸에 더듬이 둘, 짧은 발 둘인 연구단지 마스코트
  '..y....y..',
  '..k....k..',
  '...aaaa...',
  '..ahhaaa..',
  '.aaaaaaab.',
  '.akkaakkb.',
  '.aaaaaaab.',
  '.aaakkaab.',
  '..aaaaab..',
  '..kk..kk..',
];
function pixelMap(rows, size, x0, y0, colors) {
  let out = '';
  rows.forEach((row, r) => [...row].forEach((ch, c) => {
    const fill = colors[ch];
    if (!fill) return;
    const [color, opacity] = Array.isArray(fill) ? fill : [fill];
    out += `<rect x="${(x0 + c * size).toFixed(1)}" y="${(y0 + r * size).toFixed(1)}" width="${size}" height="${size}" fill="${color}"${opacity ? ` opacity="${opacity}"` : ''}/>`;
  }));
  return out;
}
function stationAlert(count) {
  if (count < 10) return '';
  const lamp = x => `<g transform="translate(${x},0)"><rect x="-7" y="-26" width="14" height="16" fill="#1b2238"/><rect x="-5" y="-24" width="10" height="10" fill="#ff4d5e" class="alert-lamp"/><rect x="-3" y="-22" width="3" height="3" fill="#ffd0d4"/><rect x="-5" y="-14" width="10" height="3" fill="#59617a"/></g>`;
  return `<g class="station-alert" transform="translate(-96,-30)" aria-hidden="true" shape-rendering="crispEdges">${lamp(-17)}${lamp(17)}</g>`;
}
const stationAlien = (x, y, hue) => `<g transform="translate(${x - 12},${y - 12})" class="landscape-tree station-alien" shape-rendering="crispEdges">${pixelMap(STATION_ALIEN, 2.6, 0, 0, {a: hue, b: '#2f8f3a', h: '#c9f58a', k: '#14182a', y: '#ffd84d'})}</g>`;
const stationRock = (x, y) => `<g transform="translate(${x},${y})" class="landscape-tree" shape-rendering="crispEdges"><path d="M-12 -6H-6V-10H8V-6H12V6H6V10H-8V6H-12Z" fill="#59617a"/><path d="M-6 -6H2V-2H-6Z" fill="#8a93ad"/><path d="M4 2H8V6H4Z" fill="#3d4459"/></g>`;
const stationSatellite = (x, y) => `<g transform="translate(${x},${y})" class="landscape-tree" shape-rendering="crispEdges"><path d="M-22 -5H-8V5H-22Z" fill="#3f6fd8"/><path d="M8 -5H22V5H8Z" fill="#3f6fd8"/><path d="M-20 -3H-10V-1H-20ZM10 -3H20V-1H10Z" fill="#8fb2f5"/><path d="M-6 -7H6V7H-6Z" fill="#e3e8f1"/><path d="M-2 -13H2V-7H-2Z" fill="#aab4c6"/><path d="M-2 -16H2V-13H-2Z" fill="#ffd84d"/></g>`;
const stationStar = (x, y) => `<g transform="translate(${x},${y})" class="landscape-tree" shape-rendering="crispEdges"><path d="M-3 -14H3V-8H8V-3H14V3H8V8H3V14H-3V8H-8V3H-14V-3H-8V-8H-3Z" fill="#1b2238"/><path d="M-1 -11H1V-6H6V-1H11V1H6V6H1V11H-1V6H-6V1H-11V-1H-6V-6H-1Z" fill="#ffd84d"/><path d="M-1 -6H1V-2H-1Z" fill="#fff6c2"/></g>`;
const stationRocket = (x, y) => `<g transform="translate(${x},${y}) rotate(-35)" class="landscape-tree" shape-rendering="crispEdges"><path d="M-5 -16H5V-12H8V10H-8V-12H-5Z" fill="#1b2238"/><path d="M-3 -14H3V-10H6V8H-6V-10H-3Z" fill="#e3e8f1"/><path d="M-2 -6H2V-2H-2Z" fill="#7fe3ff"/><path d="M-12 4H-6V12H-12ZM6 4H12V12H6Z" fill="#e0525e"/><path d="M-4 10H4V16H-4Z" fill="#ff8a3d"/><path d="M-2 14H2V19H-2Z" fill="#ffd84d"/></g>`;
function stationPlanet(cx, cy, radius) {
  const size = 8;
  let out = '';
  for (let y = -radius; y <= radius; y += size) for (let x = -radius; x <= radius; x += size) {
    const d = Math.hypot(x + size / 2, y + size / 2);
    if (d > radius) continue;
    const band = Math.floor((y + radius) / (size * 3)) % 2;
    const lit = x + y < -radius * .5;
    out += `<rect x="${cx + x}" y="${cy + y}" width="${size}" height="${size}" fill="${lit ? '#d58cff' : band ? '#7a4fd1' : '#9a6ae6'}"/>`;
  }
  const ring = `<rect x="${cx - radius - 16}" y="${cy - 4}" width="${radius * 2 + 32}" height="6" fill="#1b2238"/><rect x="${cx - radius - 14}" y="${cy - 2}" width="${radius * 2 + 28}" height="2" fill="#ffcf7a"/>`;
  return `<g shape-rendering="crispEdges" class="landscape-tree">${out}${ring}</g>`;
}
const stationDefs = () => `${[['flow-head', '#7fd0e0'], ['reference-head', '#93a3c6'], ['pending-head', '#ffbf5a']].map(([id, color]) => `<marker id="${id}" viewBox="0 0 9 9" refX="8" refY="4.5" markerWidth="9" markerHeight="9" markerUnits="userSpaceOnUse" orient="auto"><path d="M1 1L8 4.5L1 8" fill="none" stroke="${color}" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/></marker>`).join('')}<pattern id="station-stars" width="150" height="120" patternUnits="userSpaceOnUse"><rect x="12" y="18" width="3" height="3" fill="#ffffff" opacity=".85"/><rect x="74" y="9" width="2" height="2" fill="#9fd8ff"/><rect x="118" y="44" width="3" height="3" fill="#ffffff" opacity=".6"/><rect x="40" y="70" width="2" height="2" fill="#ffd84d" opacity=".8"/><rect x="96" y="96" width="3" height="3" fill="#9fd8ff" opacity=".7"/><rect x="138" y="104" width="2" height="2" fill="#ffffff"/><rect x="6" y="104" width="2" height="2" fill="#ffffff" opacity=".5"/></pattern>`;
function stationCorridors(edges) {
  return `<g aria-hidden="true" fill="none" stroke-linecap="square">${edges.map(e => `<path d="${e.path}" stroke="#0f1529" stroke-width="36"/>`).join('')}${edges.map(e => `<path d="${e.path}" stroke="#2a3456" stroke-width="28"/>`).join('')}${edges.map(e => `<path d="${e.path}" stroke="#7fe3ff" stroke-width="3" stroke-dasharray="6 14" opacity=".55"/>`).join('')}</g>`;
}
function stationScene(place, height, relations) {
  const aliens = ['#7ed957', '#57d9b4', '#b6e35a'];
  const deco = sceneSpots(place).map((s, i) => {
    if (s[0] === 'park') return stationPlanet(s[1] + 55, s[2] + 44, 36) + stationRocket(s[1] - 90, s[2] + 52);
    const kind = (s[2] + i) % 6;
    return kind === 0 ? stationAlien(s[0], s[1], aliens[i % aliens.length]) : kind === 1 ? stationSatellite(s[0], s[1])
      : kind === 2 ? stationStar(s[0], s[1]) : kind === 3 ? stationRocket(s[0], s[1]) : kind === 4 ? stationAlien(s[0], s[1], aliens[(i + 1) % aliens.length]) : stationRock(s[0], s[1]);
  }).join('');
  const sparkle = [[160, 60], [610, 90], [1080, 50], [1330, 300], [880, 420]].map(([x, y]) => `<path transform="translate(${x},${y})" d="M-1 -7H1V-1H7V1H1V7H-1V1H-7V-1H-1Z" fill="#ffffff" class="station-sparkle"/>`).join('');
  return `<g aria-hidden="true"><rect width="1440" height="${height}" fill="#0b1124"/><ellipse cx="300" cy="${height * .7}" rx="420" ry="160" fill="#26306b" opacity=".35"/><ellipse cx="1150" cy="${height * .25}" rx="360" ry="140" fill="#1d4a6b" opacity=".3"/><rect width="1440" height="${height}" fill="url(#station-stars)"/>${sparkle}${stationCorridors(campusLinks(place, relations))}${deco}</g>`;
}

// ---------- 테마 묶음 ----------
const CAMPUS_THEMES = {
  lawn: {defs: () => campusDefs(), scene: lawnScene, building: c => building(c), alert: n => reviewFire(n), alertLegend: '픽셀 불꽃 · 검토 10건 이상', alertColor: '#e87435'},
  station: {defs: () => stationDefs(), scene: stationScene, building: c => stationBuilding(c), alert: n => stationAlert(n), alertLegend: '경보등 · 검토 10건 이상', alertColor: '#ff4d5e'},
};

// ResearchCraft 연구단지 화면. 규격: researchcraft/docs/contract_dashboard_cards.md, guide_dashboard.md
// 카드 배치·선택은 card_layout.js, 그림은 campus_art.js(실험실 원본 그대로)를 쓴다.
let state = null, view = 'needs_review', deptFilter = '', limit = 20, trendRange = '7d';
let campusTime = '', pinned = false, drawerDept = '', lastSignature = '';
let period = {mode: 'all', from: '', to: '', label: '전체 기간'}, periodUnit = 'week';
const pendingCheck = new Set();
const $ = id => document.getElementById(id);
const esc = x => String(x ?? '').replace(/[&<>"']/g, c => ({'&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;'}[c]));
const fmt = n => Number(n || 0).toLocaleString('ko-KR');
const size = n => n >= 1e9 ? (n / 1e9).toFixed(2) + ' GB' : n >= 1e6 ? (n / 1e6).toFixed(1) + ' MB' : (n / 1e3).toFixed(1) + ' KB';
const VIEWS = {needs_review: '검토 필요', handled: '처리 대기', complete: '생성 완료', resolved: '처리 끝'};
const WORDS = {comment: '판단', hold: '보류', approve: '승인', reject: '반려'};
const deptInfo = folder => state.campus.departments.find(d => d.folder === folder) || {folder, label: folder, role: '', color: '#6e849a'};
const day = iso => String(iso || '').slice(0, 10);
const shortTime = iso => String(iso || '').slice(0, 16).replace('T', ' ');

// ---------- 자료 읽기 ----------
async function load(force = false) {
  const response = await fetch('/api/state');
  const next = await response.json();
  if (next.error) { $('updated').textContent = '읽기 실패 · ' + next.error; return; }
  const signature = JSON.stringify([next.cards.map(c => [c.key, c.revision, c.state, c.decision?.at, c.answer?.at]), next.history.length, next.changes.length, next.campus]);
  const typing = [...document.querySelectorAll('textarea')].some(t => t.value.trim());
  state = next;
  $('engine-version').textContent = 'ResearchCraft ' + state.version;
  $('updated').textContent = '화면 갱신 ' + shortTime(state.generated_at) + ' · 마지막 관측 ' + (state.last_observed ? shortTime(state.last_observed) : '없음 (「지금 관측」을 누르세요)');
  if (!force && (signature === lastSignature || typing)) return;
  lastSignature = signature;
  render();
}
function render() {
  document.title = state.campus.campus_name || 'ResearchCraft 연구단지';
  $('campus-title').textContent = state.campus.campus_name || '연구단지';
  renderOnboarding(); renderCampus(); renderTrend(); renderKpis(); renderPeriodTable(); renderDeptTabs(); renderCards(); renderChanges();
  if (drawerDept && $('department-drawer').classList.contains('open')) fillDepartment(drawerDept);
  $('card-errors').textContent = state.card_errors.length ? '읽지 못한 카드 ' + state.card_errors.length + '장: ' + state.card_errors.map(e => e.path + ' (' + e.error + ')').join(' · ') : '';
}

// ---------- 건설 안내(설계도 상태·빈 연구단지) ----------
function renderOnboarding() {
  const box = $('onboarding');
  const central = state.campus.departments.find(d => d.kind === 'central')?.folder || 'Central';
  if (state.status === 'blueprint') {
    box.hidden = false;
    box.innerHTML = `<h2>에이전트와 함께 연구단지 건설을 시작하세요</h2>
<p>지금 보이는 것은 ResearchCraft 설계도입니다. 연구동은 예시이고, 카드와 기록은 비어 있습니다.</p>
<ol><li>이 폴더에서 에이전트(Claude Code·Codex 등)를 열고 <b>「ResearchCraft 연구단지를 건설하자」</b>라고 말합니다.</li>
<li>에이전트가 <b>어느 경로에 지을지</b> 묻습니다. 연구자가 정합니다. 예: <code>/home/&lt;사용자&gt;/Workspace/&lt;연구단지 이름&gt;</code></li>
<li>경로를 확인하면 에이전트가 <code>python researchcraft/campus.py build --path &lt;경로&gt;</code>로 ResearchCraft 전체를 그 경로로 옮겨 짓습니다.</li>
<li>새 경로에서 <code>python researchcraft/campus.py serve</code>로 다시 열고, 중앙 부처 에이전트와 연구 방향 대화를 시작합니다.</li></ol>`;
  } else if (!state.cards.length) {
    box.hidden = false;
    box.innerHTML = `<h2>연구단지가 지어졌습니다 · 에이전트와 첫 대화를 시작하세요</h2>
<p>아직 카드가 없습니다. 부처의 수·이름·관계와 연구 주제는 연구자가 정합니다.</p>
<ol><li>중앙 부처 에이전트에게 <code>${esc(central)}/docs/questions_campus_setup.md</code>의 질문부터 함께 정하자고 말합니다.</li>
<li>예시 가설·프로토콜을 카드로 보려면 <code>python researchcraft/campus.py refresh-cards</code>, 관측을 시작하려면 「지금 관측」을 누릅니다.</li>
<li>자료가 생기면 카드를 만들기 전에 <code>survey-data</code>로 자료 형식을 먼저 검토합니다.</li></ol>`;
  } else box.hidden = true;
}

// ---------- 기간 ----------
function cardDate(c) {
  if (c.identity?.date) return c.identity.date;
  const ns = Number(String(c.revision).split(':')[0]);
  return ns ? new Date(ns / 1e6).toISOString().slice(0, 10) : '';
}
function inPeriod(c) {
  if (period.mode === 'all') return true;
  const d = cardDate(c);
  return (!period.from || d >= period.from) && (!period.to || d <= period.to);
}
function isoDay(date) { return new Date(date.getTime() - date.getTimezoneOffset() * 6e4).toISOString().slice(0, 10); }
function setPeriod(mode, from = '', to = '', label = '') {
  const today = new Date();
  const back = n => isoDay(new Date(today.getTime() - n * 864e5));
  if (mode === 'today') period = {mode, from: isoDay(today), to: isoDay(today), label: '오늘'};
  else if (mode === '7d') period = {mode, from: back(6), to: isoDay(today), label: '최근 1주'};
  else if (mode === '30d') period = {mode, from: back(29), to: isoDay(today), label: '최근 1달'};
  else if (mode === 'custom') period = {mode, from, to, label: label || ((from || '처음') + ' ~ ' + (to || '지금'))};
  else period = {mode: 'all', from: '', to: '', label: '전체 기간'};
  limit = 20;
  render();
}
function periodKey(dateText, unit) {
  if (!dateText) return '날짜 없음';
  if (unit === 'day') return dateText;
  if (unit === 'month') return dateText.slice(0, 7);
  const d = new Date(dateText + 'T00:00:00');
  const monday = new Date(d.getTime() - ((d.getDay() + 6) % 7) * 864e5);
  return isoDay(monday);
}
function periodRange(key, unit) {
  if (key === '날짜 없음') return ['', ''];
  if (unit === 'day') return [key, key];
  if (unit === 'month') { const [y, m] = key.split('-').map(Number); return [key + '-01', isoDay(new Date(y, m, 0))]; }
  const start = new Date(key + 'T00:00:00');
  return [key, isoDay(new Date(start.getTime() + 6 * 864e5))];
}
function periodLabel(key, unit) {
  if (unit !== 'week' || key === '날짜 없음') return key;
  const [a, b] = periodRange(key, unit);
  return a + ' ~ ' + b.slice(5) + ' 주';
}
function renderPeriodTable() {
  const cards = state.cards.filter(c => !deptFilter || c.department === deptFilter);
  const rows = new Map();
  for (const c of cards) {
    const key = periodKey(cardDate(c), periodUnit);
    if (!rows.has(key)) rows.set(key, {needs_review: [], handled: [], complete: [], resolved: []});
    rows.get(key)[c.state].push(c);
  }
  const keys = [...rows.keys()].sort().reverse().slice(0, 16);
  const top = Math.max(1, ...keys.map(k => Object.values(rows.get(k)).reduce((n, list) => n + list.length, 0)));
  document.querySelectorAll('[data-period-unit]').forEach(b => b.classList.toggle('active', b.dataset.periodUnit === periodUnit));
  $('period-scope').textContent = (deptFilter ? deptInfo(deptFilter).label : '전체 연구동') + ' · 기준: 카드 대상 날짜(identity.date, 없으면 카드 갱신일)';
  $('period-table').innerHTML = keys.length ? `<table><thead><tr><th>기간</th>${Object.entries(VIEWS).map(([k, v]) => `<th>${v}</th>`).join('')}<th>검토 종류</th><th></th></tr></thead><tbody>${keys.map(key => {
    const row = rows.get(key);
    const total = Object.values(row).reduce((n, list) => n + list.length, 0);
    const kinds = new Map();
    for (const c of [...row.needs_review, ...row.handled]) kinds.set(c.kind_label || c.tool, (kinds.get(c.kind_label || c.tool) || 0) + 1);
    const active = period.mode === 'custom' && period.label === periodLabel(key, periodUnit);
    return `<tr class="${active ? 'period-active' : ''}"><td>${esc(periodLabel(key, periodUnit))}</td>${Object.keys(VIEWS).map(state => `<td>${row[state].length ? `<button class="period-cell ${state}" data-period="${esc(key)}" data-period-state="${state}">${row[state].length}</button>` : '<span class="muted">0</span>'}</td>`).join('')}<td class="small">${[...kinds].sort((a, b) => b[1] - a[1]).slice(0, 3).map(([k, n]) => esc(k) + ' ' + n).join(' · ') || '<span class="muted">없음</span>'}</td><td class="period-bar"><span style="width:${Math.round(100 * total / top)}%"></span></td></tr>`;
  }).join('')}</tbody></table>` : '<p class="muted">아직 카드가 없습니다.</p>';
  $('period-table').querySelectorAll('[data-period]').forEach(b => b.onclick = () => {
    const [from, to] = periodRange(b.dataset.period, periodUnit);
    view = b.dataset.periodState;
    if (b.dataset.period === '날짜 없음') setPeriod('all');
    else setPeriod('custom', from, to, periodLabel(b.dataset.period, periodUnit));
    $('work-list').scrollIntoView({behavior: 'smooth'});
  });
}

// ---------- 연구단지 관계망 ----------
const SLOTS = [[1, 0], [1, 1], [0, 0], [0, 1], [2, 0], [2, 1], [1, 2], [0, 2], [2, 2], [1, 3], [0, 3], [2, 3]];
function layout() {
  const depts = state.campus.departments;
  const used = new Set(depts.filter(d => d.slot).map(d => d.slot.join(',')));
  const free = SLOTS.filter(s => !used.has(s.join(',')));
  let extra = 4;
  const order = [...depts.filter(d => d.kind === 'central'), ...depts.filter(d => d.kind === 'dashboard'), ...depts.filter(d => !['central', 'dashboard'].includes(d.kind))];
  const place = {};
  for (const d of order) {
    let slot = d.slot;
    if (!slot) { slot = free.shift(); if (!slot) { slot = [(extra - 4) % 3, Math.floor((extra - 4) / 3) + 4]; extra++; } }
    place[d.folder] = {x: 230 + slot[0] * 490, y: 110 + slot[1] * ROW_STEP};
  }
  return place;
}
// 연결선: 길과 같은 경로(campusRoute)를 따르되 두 패널의 테두리에서 끊는다. 이름표는 가장 긴 구간의 가운데.
function edgePath(a, b) {
  const pts = campusRoute(a, b).map(p => [...p]);
  const trim = (p, q) => {               // p(연구동 가운데)에서 q 쪽으로 패널 테두리까지 옮긴다
    if (p[1] === q[1]) p[0] += q[0] > p[0] ? 145 : -145;
    else p[1] += q[1] > p[1] ? 90 : -70;
  };
  trim(pts[0], pts[1]);
  trim(pts[pts.length - 1], pts[pts.length - 2]);
  // 이름표 후보: 긴 구간부터, 구간의 가운데·1/3·2/3 지점
  const spots = [];
  pts.slice(0, -1).map((p, i) => [p, pts[i + 1]]).sort((u, v) => (Math.abs(v[1][0] - v[0][0]) + Math.abs(v[1][1] - v[0][1])) - (Math.abs(u[1][0] - u[0][0]) + Math.abs(u[1][1] - u[0][1])))
    .forEach(([p, q]) => [.5, .33, .67].forEach(t => spots.push([p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t, p[0] === q[0]])));
  return {path: routePath(pts), pts, spots, lx: spots[0][0], ly: spots[0][1]};
}
// 이름표 자리: 다른 이름표·연구동 패널·다른 연결선과 겹치지 않는 첫 후보(모두 겹치면 첫 후보).
// 세로 구간에서는 선 옆(왼쪽·오른쪽)도 후보로 본다.
function placeLabels(edges, place) {
  const boxes = Object.values(place).map(p => [p.x - 150, p.y - 75, p.x + 150, p.y + 95]);
  const hit = (b, c) => b[0] < c[2] && c[0] < b[2] && b[1] < c[3] && c[1] < b[3];
  const lines = edges.map(e => e.pts.slice(0, -1).map((p, i) => {
    const q = e.pts[i + 1];
    return [Math.min(p[0], q[0]) - 3, Math.min(p[1], q[1]) - 3, Math.max(p[0], q[0]) + 3, Math.max(p[1], q[1]) + 3];
  }));
  edges.forEach((e, k) => {
    if (!e.label) return;                   // 이름표 없는 관계는 선만
    const w = Math.max(70, e.label.length * 11 + 24);
    const box = ([x, y]) => [x - w / 2 - 4, y - 16, x + w / 2 + 4, y + 16];
    const others = lines.filter((_, j) => j !== k).flat();
    const candidates = [];
    e.spots.forEach(([x, y, vertical]) => {
      candidates.push([x, y]);
      if (vertical) candidates.push([x + w / 2 + 10, y], [x - w / 2 - 10, y]);
    });
    const free = c => !boxes.some(b => hit(b, box(c))) && !others.some(b => hit(b, box(c)));
    const pick = candidates.find(free) || candidates.find(c => !boxes.some(b => hit(b, box(c)))) || candidates[0];
    [e.lx, e.ly] = pick;
    boxes.push(box(pick));
  });
  return edges;
}
function snapshotAt() {
  if (!state.history.length) return null;
  return (campusTime && state.history.find(h => h.at === campusTime)) || state.history.at(-1);
}
function deptCounts(folder) {
  const mine = state.cards.filter(c => c.department === folder);
  const n = s => mine.filter(c => c.state === s).length;
  return {review: n('needs_review'), handled: n('handled'), complete: n('complete'), resolved: n('resolved')};
}
function mapTheme() {
  const chosen = localStorage.getItem('rc-map-theme');
  return CAMPUS_THEMES[chosen] ? chosen : CAMPUS_THEMES[state.campus.map_theme] ? state.campus.map_theme : 'lawn';
}
function renderThemeButtons() {
  const theme = mapTheme();
  $('map-theme').innerHTML = Object.entries(MAP_THEMES).map(([key, name]) => `<button data-map-theme="${key}" class="${key === theme ? 'active' : ''}" aria-pressed="${key === theme}">${name}</button>`).join('');
  $('legend-alert').innerHTML = `<i class="legend-dot" style="background:${CAMPUS_THEMES[theme].alertColor}"></i>${CAMPUS_THEMES[theme].alertLegend}`;
}
function renderCampus() {
  const place = layout();
  const depts = state.campus.departments;
  const theme = mapTheme(), T = CAMPUS_THEMES[theme];
  const height = campusHeight(place);
  renderThemeButtons();
  const snap = snapshotAt();
  const seenPairs = new Set();               // 같은 두 연구동 사이는 한 번만(map-check가 주의로 알림)
  const edges = placeLabels(confirmedRelations(state.campus.relations).filter(r => {
    const key = [r.from, r.to].sort().join('|');
    if (!place[r.from] || !place[r.to] || r.from === r.to || seenPairs.has(key)) return false;
    seenPairs.add(key);
    return true;
  }).map(r => ({...r, label: (r.label || '').trim()})).map(r => ({...r, ...edgePath(place[r.from], place[r.to])})), place);
  const markup = edges.map(e => {
    const width = Math.max(70, e.label.length * 11 + 24);
    const caption = e.label ? `<g class="edge-caption" transform="translate(${e.lx},${e.ly})"><rect x="${-width / 2}" y="-13" width="${width}" height="26" rx="9"/><text class="edge-label" text-anchor="middle" dominant-baseline="central">${esc(e.label)}</text></g>` : '';
    return `<g class="campus-connection"><title>${esc(e.from + ' → ' + e.to + (e.label ? ' · ' + e.label : ''))}</title><path d="${e.path}" class="flow-edge ${e.kind === 'reference' ? 'reference' : ''}" marker-end="url(#${e.kind === 'reference' ? 'reference-head' : 'flow-head'})"/>${caption}</g>`;
  }).join('');
  const nodes = depts.map(d => {
    const p = place[d.folder], s = deptCounts(d.folder), i = snap?.departments?.[d.folder];
    const pending = s.review + s.handled;
    const flag = s.review ? '검토 필요 ' + s.review + (s.handled ? ' · 처리 대기 ' + s.handled : '') : s.handled ? '처리 대기 ' + s.handled : s.complete ? '생성 완료 ' + s.complete : '카드 없음';
    const tone = s.review ? '#b67219' : s.handled ? '#7a5a00' : s.complete ? '#188775' : '#6e849a';
    const folders = Object.entries(i?.by_folder || {}).sort((a, b) => b[1] - a[1]).slice(0, 2);
    // 미관측: 파일 수·용량 집계(observe)가 아직 없거나, 고른 시점의 관측에 이 연구동이 없을 때
    const unobserved = !state.history.length ? ['아직 관측 전', '「지금 관측」 누르기'] : ['이 시점 기록 없음', '「지금 관측」 누르기'];
    const unobservedTitle = i ? '' : '\n미관측: ' + (!state.history.length ? '이 연구동의 파일 수·용량을 아직 집계하지 않았습니다.' : '고른 시점의 관측에 이 연구동이 없습니다(그 뒤에 생겼거나 등록이 바뀜).') + ' 위의 「지금 관측」을 누르면 지금 상태를 집계합니다.';
    const open = drawerDept === d.folder && $('department-drawer').classList.contains('open');
    return `<g class="campus-node ${open ? 'selected' : ''} ${s.review >= 10 ? 'review-overload' : ''}" transform="translate(${p.x},${p.y})" role="button" tabindex="0" data-building="${esc(d.folder)}" aria-label="${esc(d.folder + ' ' + d.label + ', ' + flag)}. 상세 보기"><title>${esc(d.label)}\n${esc(d.role)}${s.review >= 10 ? '\n검토 누적 경고: ' + s.review + '건. 불꽃은 검토 필요 10건 이상을 뜻합니다.' : ''}${unobservedTitle}\n클릭하면 상세 자료를 확인할 수 있습니다.</title><rect class="node-shadow" x="-143" y="-65" width="290" height="160" rx="14"/><rect class="node-panel" x="-145" y="-70" width="290" height="160" rx="14"/><path d="M-129 -69H129" stroke="${esc(d.color || '#6e849a')}" stroke-width="3" opacity=".6"/>${T.building(d.color || '#6e849a')}${T.alert(s.review)}<text class="node-title" x="-50" y="-40">${esc(d.folder)}</text><text class="node-role" x="-50" y="-18">${esc(d.label)}</text><line x1="-125" x2="125" y1="12" y2="12" stroke="#e4e9de"/><line x1="10" x2="10" y1="22" y2="82" stroke="#e4e9de"/><text class="node-value" x="-125" y="37">${i ? fmt(i.files) + '개 · ' + size(i.bytes) : '미관측'}</text>${(i ? folders.map(([k, v]) => k + ' ' + fmt(v)) : unobserved).map((t, n) => `<text class="node-role" x="-125" y="${57 + n * 18}">${esc(t)}</text>`).join('')}<circle cx="27" cy="32" r="4" fill="${tone}"/><text class="node-flag" x="36" y="37" fill="${tone}">${esc(flag)}</text><text class="node-git" x="23" y="57">${esc((d.role || '').slice(0, 16) + ((d.role || '').length > 16 ? '…' : ''))}</text></g>${pending ? `<g class="output-count" transform="translate(${p.x + 130},${p.y - 63})" role="button" tabindex="0" data-output-department="${esc(d.folder)}" aria-label="${esc(d.folder)} 검토 ${pending}건 보기"><path class="output-shadow" d="${reviewBubble()}" transform="translate(3 4)"/><path class="output-bubble" d="${reviewBubble()}"/><path class="output-highlight" d="M-21-13H20V-10H-21Z"/><text y="1" dominant-baseline="central" text-anchor="middle">${pending}</text></g>` : ''}`;
  }).join('');
  $('campus-map').classList.toggle('theme-station', theme === 'station');
  $('campus-map').innerHTML = `<svg viewBox="0 0 1440 ${height}" aria-label="부처 관계망 · 배경 ${MAP_THEMES[theme]}"><defs>${T.defs()}</defs>${T.scene(place, height, state.campus.relations)}${markup}${nodes}</svg>`;
  const host = $('campus-map');
  host.querySelectorAll('[data-building]').forEach(n => { n.onclick = () => openDepartment(n.dataset.building); n.onkeydown = e => { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); openDepartment(n.dataset.building); } }; });
  host.querySelectorAll('[data-output-department]').forEach(n => { n.onclick = () => showDepartment(n.dataset.outputDepartment, deptCounts(n.dataset.outputDepartment).review ? 'needs_review' : 'handled'); });
  if (state.status === 'blueprint') { $('campus-time-label').textContent = '설계도 · 예시 연구동'; } else
  $('campus-time-label').textContent = campusTime && snap ? shortTime(snap.at) + ' 관측 · 연구동의 파일 수·용량이 이 시점 값입니다' : '현재 관측' + (snap ? ' · ' + shortTime(snap.at) : ' 없음');
  $('flow-basis').textContent = (state.campus.relations || []).length ? '연결선은 campus.json에 등록하고 연구자가 확인한 관계입니다. 실선은 입력·처리 연결, 점선은 계획·근거 참조입니다. 실제 전송이 실행됐다는 뜻은 아닙니다.' : '아직 등록된 관계가 없습니다. 관계는 연구자가 campus.json의 relations에서 정합니다.';
  const proposed = (state.campus.relations || []).filter(r => (r.status || 'confirmed') === 'proposed');
  if (proposed.length) {           // 확인 전 관계: 길을 내지 않고 목록으로만
    const note = document.createElement('div');
    note.className = 'proposed-relations';
    note.innerHTML = `<strong>확인 전 관계 ${proposed.length}건</strong> · 연구자가 확인하기 전이라 길을 내지 않았습니다. 확인되면 <code>status</code>를 <code>confirmed</code>로 바꿉니다.<ul>${proposed.map(r => `<li>${esc(deptInfo(r.from)?.label || r.from)} → ${esc(deptInfo(r.to)?.label || r.to)}${r.label ? ' · ' + esc(r.label) : ''}</li>`).join('')}</ul>`;
    $('flow-basis').append(note);
  }
  const mapProblems = state.map_problems || [];
  if (mapProblems.length) {        // 관계망 미관 점검(researchcraft/docs/rules_campus_map_review.md)
    const note = document.createElement('div');
    note.className = 'map-problems';
    note.innerHTML = `<strong>관계망 점검 ${mapProblems.length}건</strong> · 에이전트에게 「관계망 점검해 줘」라고 하면 <code>campus.py map-check --suggest</code>로 고칠 배치를 제안합니다.<ul>${mapProblems.map(p => `<li>${esc(p.message)}</li>`).join('')}</ul>`;
    $('flow-basis').append(note);
  }
}

// ---------- 워크스페이스 변화 ----------
function trendPoints() {
  const span = {'1d': 1, '7d': 7, '30d': 30}[trendRange];
  const list = state.history.map(h => ({at: h.at, t: Date.parse(h.at), files: Object.values(h.departments).reduce((n, d) => n + d.files, 0), bytes: Object.values(h.departments).reduce((n, d) => n + d.bytes, 0)}));
  if (!span || !list.length) return list;
  const end = list.at(-1).t;
  return list.filter(p => p.t >= end - span * 864e5);
}
function renderTrend() {
  document.querySelectorAll('[data-range]').forEach(b => b.classList.toggle('active', b.dataset.range === trendRange));
  const pts = trendPoints();
  $('trend-legend').innerHTML = '<span class="key count">파일 수</span><span class="key bytes">용량</span>';
  const changes = state.changes.filter(c => !pts.length || Date.parse(c.at) >= pts[0].t);
  $('extensions').innerHTML = `<span class="badge">관측 ${pts.length}회</span> <span class="badge">문서 변경 ${changes.length}건</span>`;
  if (pts.length < 2) { $('chart').innerHTML = '<p class="muted">관측이 두 번 이상 쌓이면 추이가 그려집니다. 「지금 관측」 또는 예약 관측(researchcraft/docs/guide_dashboard.md)을 쓰세요.</p>'; return; }
  const W = 1200, H = 190, L = 70, R = 70, T = 14, B = 30;
  const t0 = pts[0].t, t1 = pts.at(-1).t || t0 + 1;
  const scale = key => { const v = pts.map(p => p[key]); const lo = Math.min(...v), hi = Math.max(...v); return x => T + (H - T - B) * (hi === lo ? 0.5 : 1 - (x - lo) / (hi - lo)); };
  const yf = scale('files'), yb = scale('bytes');
  const xf = t => L + (W - L - R) * (t1 === t0 ? 1 : (t - t0) / (t1 - t0));
  const line = (key, y) => pts.map((p, i) => (i ? 'L' : 'M') + xf(p.t).toFixed(1) + ' ' + y(p[key]).toFixed(1)).join('');
  const last = pts.at(-1);
  $('chart').innerHTML = `<svg class="trend-svg" viewBox="0 0 ${W} ${H}" role="img" aria-label="워크스페이스 파일 수와 용량 추이"><line class="trend-axis" x1="${L}" x2="${W - R}" y1="${H - B}" y2="${H - B}"/><path class="trend-line count" d="${line('files', yf)}"/><path class="trend-line bytes" d="${line('bytes', yb)}"/><text class="trend-tick count" x="${L - 8}" y="${yf(last.files)}" text-anchor="end">${fmt(last.files)}</text><text class="trend-tick bytes" x="${W - R + 8}" y="${yb(last.bytes)}">${size(last.bytes)}</text><text class="trend-tick" x="${L}" y="${H - 8}">${esc(shortTime(pts[0].at))}</text><text class="trend-tick" x="${W - R}" y="${H - 8}" text-anchor="end">${esc(shortTime(last.at))}</text><g id="trend-cursor"></g><rect id="trend-hit" x="${L}" y="0" width="${W - L - R}" height="${H}" fill="transparent"/></svg>`;
  const hit = $('trend-hit'), svg = hit.ownerSVGElement;
  const pick = event => {
    const box = svg.getBoundingClientRect();
    const x = (event.clientX - box.left) * W / box.width;
    let best = pts[0];
    for (const p of pts) if (Math.abs(xf(p.t) - x) < Math.abs(xf(best.t) - x)) best = p;
    return best;
  };
  const show = p => {
    $('trend-cursor').innerHTML = `<line class="trend-cursor-line" x1="${xf(p.t)}" x2="${xf(p.t)}" y1="${T}" y2="${H - B}"/><circle class="trend-dot count" cx="${xf(p.t)}" cy="${yf(p.files)}" r="5"/><circle class="trend-dot bytes" cx="${xf(p.t)}" cy="${yb(p.bytes)}" r="5"/>`;
    $('trend-readout').textContent = shortTime(p.at) + ' · 파일 ' + fmt(p.files) + '개 · ' + size(p.bytes) + (pinned ? ' · 고정됨(다시 누르면 해제)' : '');
    if (campusTime !== p.at) { campusTime = p.at; renderCampus(); }
  };
  hit.onmousemove = e => { if (!pinned) show(pick(e)); };
  hit.onmouseleave = () => { if (!pinned) { campusTime = ''; $('trend-cursor').innerHTML = ''; $('trend-readout').textContent = '그래프 위에 올리면 그 시점의 관측값이 연구동에 표시됩니다 · 누르면 고정'; renderCampus(); } };
  hit.onclick = e => { pinned = !pinned; show(pick(e)); };
}

// ---------- 수치 카드·부처 탭 ----------
function renderKpis() {
  const base = state.cards.filter(c => (!deptFilter || c.department === deptFilter) && inPeriod(c));
  const hints = {needs_review: '사람의 판단이 필요한 카드', handled: '판단을 남겨 에이전트 처리를 기다리는 카드', complete: '생성 완료 카드', resolved: '에이전트가 처리를 마친 검토 카드'};
  $('kpis').innerHTML = Object.entries(VIEWS).map(([key, label]) => `<button class="box kpi ${view === key ? 'kpi-active' : ''}" data-kpi="${key}"><span>${label}</span><b>${fmt(base.filter(c => c.state === key).length)}</b><span>${hints[key]}</span></button>`).join('');
  $('kpis').querySelectorAll('[data-kpi]').forEach(b => b.onclick = () => { view = b.dataset.kpi; limit = 20; render(); });
}
function renderDeptTabs() {
  const tabs = [['', '전체'], ...state.campus.departments.map(d => [d.folder, d.label])];
  $('dept-tabs').innerHTML = tabs.map(([key, label]) => `<button class="${deptFilter === key ? 'active' : ''}" data-dept="${esc(key)}">${esc(label)} <span class="count-dot">${fmt(state.cards.filter(c => (!key || c.department === key) && c.state === view && inPeriod(c)).length) || ''}</span></button>`).join('');
  $('dept-tabs').querySelectorAll('[data-dept]').forEach(b => b.onclick = () => { deptFilter = b.dataset.dept; limit = 20; render(); });
  document.querySelectorAll('[data-period-mode]').forEach(b => b.classList.toggle('active', b.dataset.periodMode === period.mode));
  $('period-from').value = period.from; $('period-to').value = period.to;
  $('kpi-filter').textContent = VIEWS[view] + ' · ' + (deptFilter ? deptInfo(deptFilter).label : '전체 연구동') + ' · ' + period.label;
}
function showDepartment(folder, nextView) {
  deptFilter = folder; view = nextView; limit = 20; closeDepartment(); render();
  $('work-list').scrollIntoView({behavior: 'smooth'});
}

// ---------- 카드 목록 ----------
const selectionPanel = addCardElement($('card-list-tools'), 'div', '');
selectionPanel.className = 'card batch-review';
const selection = selectionBar(selectionPanel, syncSelection);
const copyButton = addCardElement(selection.toolbar, 'button', '에이전트 요청 복사');
copyButton.type = 'button';
const batchForm = addCardElement(selectionPanel, 'form', '');
batchForm.className = 'batch-decision';
const batchNote = addCardElement(batchForm, 'textarea', '');
batchNote.placeholder = '선택한 카드 전체에 남길 판단 근거·요청';
batchNote.setAttribute('aria-label', '선택한 카드 판단');
const batchSave = addCardElement(batchForm, 'button', '선택한 카드 판단 저장');
batchSave.type = 'submit';
const batchStatus = addCardElement(selectionPanel, 'p', '');
batchStatus.setAttribute('role', 'status');
batchStatus.className = 'muted';
let listed = [];

function listItems() {
  const order = (a, b) => cardDate(b).localeCompare(cardDate(a)) || String(a.identity.subject_id).localeCompare(String(b.identity.subject_id)) || String(a.identity.item_id).localeCompare(String(b.identity.item_id));
  return state.cards.filter(c => c.state === view && (!deptFilter || c.department === deptFilter) && inPeriod(c)).sort(order);
}
function syncSelection() {
  const active = selection.sync($('cards'), listed, c => c.key, c => c.kind, c => c.kind_label);
  copyButton.disabled = !active.length;
  const blocked = active.some(c => pendingCheck.has(c.key) || (c.evidence_changed || []).length);
  batchSave.disabled = !active.length || blocked || active.length > 200;
  batchSave.textContent = active.length ? `선택한 ${active.length}장 판단 저장` : '선택한 카드 판단 저장';
  if (blocked) batchStatus.textContent = '근거가 바뀐 카드가 선택돼 있습니다. 새로고침 뒤 현재 판을 확인하세요.';
  return active;
}
function identityText(c) {
  const w = c.identity || {};
  return [w.subject_id, w.date, w.item_id, w.condition].filter(Boolean).join(' · ');
}
function agentRequest(cards) {
  const lines = ['다음 연구단지 카드를 처리해 주세요.',
    '먼저 저장소 루트의 AGENTS.md, 대상 부처의 AGENTS.md, researchcraft/docs/contract_dashboard_cards.md를 읽고 실제 근거를 확인하세요.', ''];
  for (const c of cards) {
    lines.push(`[${VIEWS[c.state]}] ${c.department} · ${c.tool} · ${identityText(c)}`);
    if (c.review) lines.push('문제: ' + c.review.issue + ' · ' + (c.review.reasons || []).join('; '));
    if (c.decision) lines.push(`내 판단: ${WORDS[c.decision.decision] || c.decision.decision} · ${c.decision.note} (${shortTime(c.decision.at)})`);
    if (c.answer) lines.push('이전 에이전트 답: ' + c.answer.summary);
    lines.push('판단 키: ' + c.key, '카드: ' + c.card_path, '근거: ' + ((c.source || []).join(', ') || '카드 참조'), '');
  }
  lines.push('처리 방법: 원인을 고쳤다면 카드를 만든 코드를 다시 돌려 카드를 갱신하세요(campus.json의 card_producers). 원본은 그대로 두고 처리를 마쳤거나 사용자 확인이 필요하면:',
    'python researchcraft/campus.py resolve <판단 키…> --status resolved|needs_user --summary "<한 줄 요약>" --report <부처>/docs/log_handoffs.md',
    '서술은 대상 부처 docs/log_handoffs.md 끝에 인계 형식으로 추가하세요.',
    '이 요청은 원본·완료 산출물의 수정, 외부 시스템 쓰기, 재시도를 승인하지 않습니다. 필요하면 사용자에게 먼저 물으세요.');
  return lines.join('\n');
}
async function copyText(text, button) {
  try { await navigator.clipboard.writeText(text); button.textContent = '복사 완료'; }
  catch (error) {
    const box = document.createElement('textarea'); box.value = text; box.style.cssText = 'display:block;width:100%;min-height:220px;margin:12px 0';
    button.insertAdjacentElement('afterend', box); box.focus(); box.select();
    let copied = false; try { copied = document.execCommand('copy'); } catch (ignore) {}
    if (copied) { box.remove(); button.textContent = '복사 완료'; } else { button.textContent = '선택된 내용을 Ctrl+C로 복사'; box.addEventListener('blur', () => box.remove(), {once: true}); }
  }
  setTimeout(() => { button.textContent = '에이전트 요청 복사'; }, 2500);
}
copyButton.onclick = () => copyText(agentRequest(syncSelection()), copyButton);
async function saveDecision(cards, decision, note, statusLine) {
  statusLine.textContent = '저장 중';
  const response = await fetch('/api/decision', {method: 'POST', headers: {'Content-Type': 'application/json', 'X-Campus-Token': state.token},
    body: JSON.stringify({items: cards.map(c => ({key: c.key, revision: c.revision})), decision, note})});
  const text = await response.text();
  if (!response.ok) {
    if (response.status === 409) cards.forEach(c => pendingCheck.add(c.key));
    statusLine.textContent = '저장 안 됨 · ' + text;
    await load(true);
    return false;
  }
  cards.forEach(c => pendingCheck.delete(c.key));
  selection.selected.clear();
  cards.forEach(c => selection.selected.add(c.key));
  if (view !== 'handled') view = 'handled';
  statusLine.textContent = '';
  batchStatus.textContent = cards.length + '장 저장 · 처리 대기로 옮겼습니다. 「에이전트 요청 복사」로 넘기세요.';
  await load(true);
  return true;
}
batchForm.onsubmit = async event => {
  event.preventDefault();
  const active = syncSelection();
  if (!active.length) return;
  if (await saveDecision(active, 'comment', batchNote.value, batchStatus)) batchNote.value = '';
};

function renderCards() {
  listed = listItems();
  const grid = $('cards');
  grid.replaceChildren();
  $('list-heading').textContent = VIEWS[view];
  $('scope').textContent = `${fmt(listed.length)}장 · ${period.label}`;
  if (!listed.length) {
    addCardElement(grid, 'p', view === 'needs_review' ? '이 범위에 검토할 카드가 없습니다.' : '이 범위에 카드가 없습니다.').className = 'muted';
  }
  let group = '';
  for (const c of listed.slice(0, limit)) {
    const heading = [c.identity.subject_id, cardDate(c)].filter(Boolean).join(' · ');
    if (heading !== group) {
      group = heading;
      const box = addCardElement(grid, 'div', '');
      box.className = 'review-date-group';
      addCardElement(box, 'h4', heading);
    }
    drawCard(grid, c);
  }
  if (listed.length > limit) {
    const more = addCardElement(grid, 'button', `더 보기 (${fmt(listed.length - limit)}장 남음)`);
    more.type = 'button'; more.className = 'more-cards';
    more.onclick = () => { limit += 20; renderCards(); };
  }
  syncSelection();
}
function drawCard(grid, c) {
  const dept = deptInfo(c.department);
  const basics = Object.entries(c.parameters || {}).slice(0, 4).map(([k, v]) => k + ' ' + v);
  const summaryText = (c.summary || []).map(s => s.label + ' ' + fmt(s.value) + (s.unit || '')).join(' · ');
  const isReview = c.status === 'needs_review';
  const canSave = !pendingCheck.has(c.key) && !(c.evidence_changed || []).length;
  layoutCard(grid, {
    id: c.key, status: c.state === 'resolved' ? 'complete' : c.state,
    title: c.identity.item_id + (c.identity.condition ? '-' + c.identity.condition : ''),
    meta: [dept.folder, ...(basics.length ? basics : [c.title || c.tool])].join(' · '),
    figure: c.figure_url ? {href: c.figure_url} : null, figureLabel: identityText(c), figureAlt: (c.title || c.tool) + ' 대표 그림',
    info: info => {
      if (isReview) {
        addCodeText(info, 'strong', c.title || c.review.issue);
        for (const reason of c.review.reasons || []) addCodeText(info, 'span', reason);
        if (summaryText) addCodeText(info, 'span', summaryText);
      } else {
        addCodeText(info, 'strong', summaryText || c.title || c.tool);
        if (summaryText && c.title) addCodeText(info, 'span', c.title);
        for (const line of (c.details || []).slice(0, 4)) addCodeText(info, 'span', line);
      }
      if (c.decision) addCodeText(info, 'div', `내 판단 · ${WORDS[c.decision.decision] || c.decision.decision} · ${c.decision.note} · ${shortTime(c.decision.at)}`).className = 'decision-note';
      if (c.answer) addCodeText(info, 'div', (c.answer.status === 'resolved' ? '처리 완료 · ' : '에이전트 답 · 확인 필요 · ') + c.answer.summary).className = 'resolution-note' + (c.answer.status === 'needs_user' ? ' agent-answer' : '');
      if (c.stale_decision) addCardElement(info, 'span', '근거 변경 · 이전 판의 판단 기록 보존').className = 'muted';
    },
    select: card => selection.control(card, c.key, canSave),
    links: (c.link_urls || []).map(l => ({label: l.label, href: l.url, title: l.path})),
    source: box => {
      for (const s of c.source || []) addCodeText(box, 'p', s);
      if (isReview && (c.details || []).length) addCardElement(box, 'pre', c.details.join('\n'));
      if (!isReview && (c.details || []).length > 4) addCardElement(box, 'pre', c.details.slice(4).join('\n'));
      if (Object.keys(c.parameters || {}).length) addCardElement(box, 'pre', JSON.stringify(c.parameters, null, 2));
      for (const changed of c.evidence_changed || []) addCodeText(box, 'p', '카드 이후 바뀐 근거 · `' + changed + '`');
      addCodeText(box, 'p', '카드 `' + c.card_path + '` · 도구 `' + c.tool + '` · 판 ' + c.revision);
      if (c.previous_decisions) addCardElement(box, 'p', '이전 판단 ' + c.previous_decisions + '건 보존');
    },
    decision: box => {
      const form = addCardElement(box, 'form', '');
      const note = addCardElement(form, 'textarea', '');
      note.placeholder = '확인한 사항이나 제외 이유';
      note.setAttribute('aria-label', '내 판단');
      const actions = ['comment', ...((c.review || {}).actions || [])];
      let pick = null;
      if (actions.length > 1) {
        pick = addCardElement(form, 'select', '');
        for (const a of actions) { const o = addCardElement(pick, 'option', WORDS[a] || a); o.value = a; }
      }
      const save = addCardElement(form, 'button', '판단 저장');
      save.type = 'submit';
      const line = addCardElement(form, 'p', canSave ? '' : '근거 변경 · 현재 자료를 다시 확인한 뒤 판단을 저장할 수 있습니다.');
      save.disabled = !canSave;
      form.onsubmit = async event => { event.preventDefault(); if (await saveDecision([c], pick ? pick.value : 'comment', note.value, line)) note.value = ''; };
    },
  });
}

// ---------- 문서 변경 ----------
function renderChanges() {
  const rows = state.changes.filter(c => !deptFilter || c.department === deptFilter).slice(0, 60);
  $('changes-count').textContent = rows.length ? `최근 ${rows.length}건` : '없음';
  $('change-list').innerHTML = rows.map(c => `<p class="small"><span class="badge">${{added: '추가', modified: '변경', removed: '경로 미검출'}[c.kind]}</span> ${esc(shortTime(c.at))} · ${c.kind === 'removed' ? `<code>${esc(c.path)}</code>` : `<button class="chip" data-view="/file?path=${encodeURIComponent(c.path)}" data-title="${esc(c.path)}">${esc(c.path)}</button>`}</p>`).join('') || '<p class="muted">관측 사이에 바뀐 문서가 없습니다. 작성자와 변경 이유는 기록하지 않습니다.</p>';
}

// ---------- 연구동 상세 ----------
function openDepartment(folder) { drawerDept = folder; $('department-drawer').classList.add('open'); $('drawer-backdrop').classList.add('open'); renderCampus(); fillDepartment(folder); $('drawer-close').focus(); }
function closeDepartment() { $('department-drawer').classList.remove('open'); $('drawer-backdrop').classList.remove('open'); if (state) renderCampus(); }
function fillDepartment(folder) {
  const d = deptInfo(folder), s = deptCounts(folder), snap = snapshotAt(), i = snap?.departments?.[folder];
  const kinds = new Map();
  for (const c of state.cards.filter(c => c.department === folder && ['needs_review', 'handled'].includes(c.state))) kinds.set(c.kind_label || c.tool, (kinds.get(c.kind_label || c.tool) || 0) + 1);
  const check = state.cards.find(c => c.department === folder && c.tool === 'naming_check');
  const rel = (state.campus.relations || []).filter(r => r.from === folder || r.to === folder);
  const changes = state.changes.filter(c => c.department === folder).slice(0, 8);
  const producers = d.card_producers || [];
  $('drawer-title').textContent = d.label;
  $('drawer-subtitle').textContent = folder + ' · ' + d.role;
  $('drawer-body').innerHTML = `<p class="department-overview">${esc(d.role)}<br><span class="small">부처를 두는 이유와 입출력: <button class="chip" data-view="/file?path=${encodeURIComponent(folder + '/README.md')}" data-title="${esc(folder)}/README.md">README.md</button> <button class="chip" data-view="/file?path=${encodeURIComponent(folder + '/AGENTS.md')}" data-title="${esc(folder)}/AGENTS.md">AGENTS.md</button> <button class="chip" data-view="/file?path=${encodeURIComponent(folder + '/docs/log_handoffs.md')}" data-title="인계함">인계함</button></span></p>
<div class="drawer-counts">${[['complete', '생성 완료', s.complete], ['needs_review', '검토 필요', s.review], ['handled', '처리 대기', s.handled], ['resolved', '처리 끝', s.resolved]].map(([k, label, n]) => `<button data-drawer-open="${k}"><span>${label}</span><b>${fmt(n)}</b></button>`).join('')}</div>
<h3 class="drawer-section">검토하는 사항</h3>${kinds.size ? `<ul class="drawer-list">${[...kinds].sort((a, b) => b[1] - a[1]).map(([k, n]) => `<li><span>${esc(k)}</span><b class="needs">${n}건</b></li>`).join('')}</ul>` : '<p class="muted">지금 검토할 카드가 없습니다.</p>'}
<h3 class="drawer-section">규약 점검</h3>${check ? `<ul class="drawer-list"><li><span>${esc(check.title || '규약 점검')}</span><b class="${check.status === 'needs_review' ? 'needs' : 'ok'}">${check.status === 'needs_review' ? '검토 필요' : '문제 없음'}</b></li></ul>` : '<p class="muted">아직 점검하지 않았습니다. 「지금 관측」이 점검 카드를 씁니다.</p>'}
<h3 class="drawer-section">카드 생산 도구</h3>${producers.length ? `<ul class="drawer-list">${producers.map(p => `<li><span><code>${esc(p.tool)}</code></span><span class="small"><code>${esc(p.command)}</code></span></li>`).join('')}</ul>` : '<p class="muted">등록된 카드 생산 도구가 없습니다(campus.json의 card_producers).</p>'}
<h3 class="drawer-section">관계</h3>${rel.length ? `<ul class="drawer-list">${rel.map(r => `<li><span>${esc(r.from)} → ${esc(r.to)}</span><span>${r.label ? esc(r.label) + ' · ' : ''}${r.kind === 'reference' ? '참조' : '입력·처리'}${(r.status || 'confirmed') === 'proposed' ? ' · 확인 전(길 없음)' : ''}</span></li>`).join('')}</ul>` : '<p class="muted">등록된 관계가 없습니다. 관계는 연구자가 정합니다.</p>'}
<details><summary>파일·폴더 · ${i ? fmt(i.files) + '개 · ' + size(i.bytes) : '미관측'}</summary><div class="folder-grid">${Object.entries(i?.by_folder || {}).sort((a, b) => b[1] - a[1]).map(([k, n]) => `<div class="folder-tile"><strong>${esc(k)}</strong>${fmt(n)}개</div>`).join('')}</div></details>
<details><summary>최근 변경 문서</summary>${changes.map(c => `<p class="small"><span class="badge">${{added: '추가', modified: '변경', removed: '경로 미검출'}[c.kind]}</span> ${esc(c.path)}</p>`).join('') || '<p class="muted">기록된 문서 변경이 없습니다.</p>'}</details>`;
  $('drawer-body').querySelectorAll('[data-drawer-open]').forEach(b => b.onclick = () => showDepartment(folder, b.dataset.drawerOpen));
}

// ---------- 열람 창·안내·관측 ----------
document.addEventListener('click', event => {
  const target = event.target.closest('[data-view]');
  if (!target) return;
  event.preventDefault();
  $('viewer-title').textContent = target.dataset.title || target.dataset.view;
  $('viewer-raw').href = target.dataset.view;
  $('viewer-frame').src = target.dataset.view;
  $('viewer').showModal();
});
$('map-theme').addEventListener('click', event => {
  const button = event.target.closest('[data-map-theme]');
  if (!button) return;
  localStorage.setItem('rc-map-theme', button.dataset.mapTheme);   // 이 브라우저에서만 바뀐다. 연구단지 기본값은 campus.json의 map_theme
  renderCampus();
});
$('viewer-close').onclick = () => { $('viewer').close(); $('viewer-frame').src = 'about:blank'; };
$('drawer-close').onclick = closeDepartment;
$('drawer-backdrop').onclick = closeDepartment;
document.addEventListener('keydown', e => { if (e.key === 'Escape' && $('department-drawer').classList.contains('open')) closeDepartment(); });
document.querySelectorAll('[data-range]').forEach(b => b.onclick = () => { trendRange = b.dataset.range; pinned = false; campusTime = ''; renderTrend(); renderCampus(); });
document.querySelectorAll('[data-period-mode]').forEach(b => b.onclick = () => setPeriod(b.dataset.periodMode));
document.querySelectorAll('[data-period-unit]').forEach(b => b.onclick = () => { periodUnit = b.dataset.periodUnit; renderPeriodTable(); });
$('period-apply').onclick = () => setPeriod('custom', $('period-from').value, $('period-to').value);
$('observe-now').onclick = async () => {
  const button = $('observe-now'); button.disabled = true; $('observation-status').textContent = '관측 중';
  try {
    const r = await fetch('/api/observe', {method: 'POST', headers: {'Content-Type': 'application/json', 'X-Campus-Token': state.token}, body: '{}'});
    const result = await r.json();
    $('observation-status').textContent = `관측 완료 · ${shortTime(result.at)} · 문서 변경 ${result.document_changes}건 · 점검 카드 ${result.check_cards}장`;
  } catch (error) { $('observation-status').textContent = '관측 실패 · ' + error.message; }
  button.disabled = false; await load(true);
};
const GUIDE = {
  start: `<div class="guide-intro"><h3>연구단지에서 하는 일</h3><p>각 부처가 남긴 검토 카드를 한 화면에서 보고, 사람이 판단을 남기면 에이전트가 이어서 처리합니다.</p></div>
<div class="guide-steps"><article><h4>1. 본다</h4><p>연구동의 말풍선 숫자는 검토 필요·처리 대기 카드 수입니다. 기간별 검토 표에서 주·월 단위로 쌓인 카드를 고릅니다.</p></article><article><h4>2. 판단한다</h4><p>카드 맨 아래 「내 판단 남기기」 또는 선택 막대에서 여러 장을 한 번에 저장합니다. 저장한 카드는 처리 대기로 옮겨집니다.</p></article><article><h4>3. 넘긴다</h4><p>「에이전트 요청 복사」로 판단·판단 키·카드·근거 경로를 복사해 에이전트에게 붙여 넣습니다. 처리 답은 카드에 다시 보입니다.</p></article></div>
<h3>에이전트 명령</h3><pre>python researchcraft/campus.py cards --status handled [--department X]
python researchcraft/campus.py resolve &lt;판단 키&gt; --status resolved|needs_user --summary "..."
python researchcraft/campus.py observe
python researchcraft/campus.py check</pre>`,
  terms: `<div class="guide-table"><table><tr><th>표현</th><th>가리키는 것</th></tr>
<tr><td>연구단지</td><td>대시보드 전체와 연결된 운영 체계</td></tr><tr><td>관계망</td><td>위쪽 그림의 연구동과 연결선</td></tr><tr><td>연구동</td><td>관계망 안에서 부처 하나를 나타내는 건물 카드</td></tr><tr><td>부처</td><td>실제 책임과 폴더. 연구동은 부처를 화면에 표현한 것</td></tr><tr><td>수치 카드</td><td>검토 필요·처리 대기·생성 완료·처리 끝 숫자 버튼</td></tr><tr><td>검토 카드</td><td>대상 하나(세션·실행·항목)에 한 장. 그림도 그 대상 하나만</td></tr><tr><td>판</td><td>카드 파일의 크기·수정 시각. 카드가 다시 쓰이면 새 판</td></tr><tr><td>판단 키</td><td>카드를 가리키는 고정 이름 <code>card:&lt;부처&gt;/outputs/dashboard_cards/&lt;도구&gt;/&lt;대상&gt;</code></td></tr><tr><td>처리 대기</td><td>사용자가 현재 판에 판단을 남겨 에이전트 처리를 기다리는 카드</td></tr><tr><td>처리 끝</td><td>에이전트가 resolved로 기록한 검토 카드</td></tr><tr><td>문서 변경</td><td>관측 사이 md 경로·크기·수정 시각의 변화. 작성자·이유는 확정하지 않음</td></tr></table></div>
<p>상태를 섞지 않습니다: 생성 완료 ≠ 품질 통과 ≠ 분석 적격 ≠ 결과 채택. 연구 용어는 중앙 부처의 온톨로지(<code>Central/docs/ontology_terms.csv</code>)를 따릅니다.</p>`,
  structure: `<p>부처 폴더는 네 가지로만 시작합니다.</p><div class="guide-table"><table><tr><th>폴더</th><th>넣는 것</th></tr><tr><td><code>docs/</code></td><td>규약·계약·사실·질문·기록 md, 부처 전용 용어 표</td></tr><tr><td><code>scripts/</code></td><td>실행 진입점 <code>&lt;동사&gt;_&lt;대상&gt;.py</code></td></tr><tr><td><code>src/</code></td><td>재사용 구현</td></tr><tr><td><code>outputs/&lt;도구&gt;/</code></td><td>산출물과 검토 카드(<code>outputs/dashboard_cards/</code>)</td></tr></table></div><p>부처의 수·이름·관계는 연구자가 <code>campus.json</code>에서 정합니다. 새 부처: <code>python researchcraft/campus.py new-department &lt;폴더&gt; --label ... --role ...</code></p>`,
};
function showGuide(key) {
  document.querySelectorAll('[data-guide]').forEach(b => b.setAttribute('aria-selected', String(b.dataset.guide === key)));
  $('guide-content').innerHTML = GUIDE[key];
}
document.querySelectorAll('[data-guide]').forEach(b => b.onclick = () => showGuide(b.dataset.guide));
$('guide-open').onclick = () => { showGuide('start'); $('usage-guide').showModal(); };
$('guide-close').onclick = () => $('usage-guide').close();

load(true);
setInterval(() => load(false), 30000);

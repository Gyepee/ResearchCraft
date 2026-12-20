"""관계망(연구단지 화면) 미관 점검: 연구동 배치·길(관계)·이름표가 규격대로 그려지는지 화면 없이 확인한다.

규칙 원본: researchcraft/docs/rules_campus_map_review.md, 그리는 규격: contract_campus_map.md.
대시보드의 배치·경로·이름표 계산(dashboard/app.js의 layout·edgePath·placeLabels,
dashboard/campus_themes.js의 campusRoute)을 그대로 옮긴 것이다. 둘 중 하나를 고치면 다른 하나도 같이 고친다.

    python researchcraft/campus.py map-check            # 문제 목록
    python researchcraft/campus.py map-check --suggest  # 문제가 적은 배치(slot) 제안. campus.json은 고치지 않는다
"""
from __future__ import annotations

import itertools
import math

from . import registry

COLUMN_X = (230, 720, 1210)
COLUMN_GAP = 245
ROW_STEP = 240
TOP_Y = 110
SLOTS = [(1, 0), (1, 1), (0, 0), (0, 1), (2, 0), (2, 1), (1, 2), (0, 2), (2, 2), (1, 3), (0, 3), (2, 3)]
PANEL = (-145, -70, 145, 90)          # 연구동 패널: 가운데 기준 왼쪽·위·오른쪽·아래
LABEL_MAX = 14                        # 이름표 글자 수 상한(열 사이 틈 200px 안에 들어가는 길이)


def gap_below(y):
    return y + (ROW_STEP + 20) / 2


def gap_above(y):
    return y - (ROW_STEP - 20) / 2


def layout(departments):
    """app.js layout()과 같다: {folder: (x, y)}. slot이 있으면 그 칸, 없으면 순서대로 빈 칸."""
    used = {tuple(d['slot']) for d in departments if d.get('slot')}
    free = [s for s in SLOTS if s not in used]
    order = ([d for d in departments if d.get('kind') == 'central'] + [d for d in departments if d.get('kind') == 'dashboard']
             + [d for d in departments if d.get('kind') not in ('central', 'dashboard')])
    place, extra = {}, 4
    for d in order:
        slot = tuple(d['slot']) if d.get('slot') else None
        if not slot:
            if free:
                slot = free.pop(0)
            else:
                slot = ((extra - 4) % 3, (extra - 4) // 3 + 4)
                extra += 1
        place[d['folder']] = (230 + slot[0] * 490, TOP_Y + slot[1] * ROW_STEP)
    return place


def route(a, b):
    """campus_themes.js campusRoute()와 같다: 가운데에서 가운데까지 꺾은선 점 목록."""
    dx = round((b[0] - a[0]) / (COLUMN_GAP * 2))
    dy = round((b[1] - a[1]) / ROW_STEP)
    if (dy == 0 and abs(dx) == 1) or (dx == 0 and abs(dy) == 1):
        return [a, b]
    if dx > 0:
        gx = a[0] + COLUMN_GAP
    elif dx < 0:
        gx = a[0] - COLUMN_GAP
    else:
        gx = a[0] + COLUMN_GAP if a[0] < COLUMN_X[2] else a[0] - COLUMN_GAP
    if abs(dx) == 1 and abs(dy) == 1:
        return [a, (gx, a[1]), (gx, b[1]), b]
    gy = gap_below(b[1]) if dy < 0 else gap_above(b[1])
    return [a, (gx, a[1]), (gx, gy), (b[0], gy), b]


def trimmed(points):
    """app.js edgePath()처럼 양 끝을 패널 테두리까지 당긴 연결선 점 목록."""
    pts = [list(p) for p in points]

    def trim(p, q):
        if p[1] == q[1]:
            p[0] += 145 if q[0] > p[0] else -145
        else:
            p[1] += 90 if q[1] > p[1] else -70
    trim(pts[0], pts[1])
    trim(pts[-1], pts[-2])
    return [tuple(p) for p in pts]


def _segments(points):
    return list(zip(points, points[1:]))


def _box(segment, pad=3):
    (x1, y1), (x2, y2) = segment
    return (min(x1, x2) - pad, min(y1, y2) - pad, max(x1, x2) + pad, max(y1, y2) + pad)


def _hit(b, c):
    return b[0] < c[2] and c[0] < b[2] and b[1] < c[3] and c[1] < b[3]


def _panel(center, pad=0):
    x, y = center
    return (x + PANEL[0] - pad, y + PANEL[1] - pad, x + PANEL[2] + pad, y + PANEL[3] + pad)


def label_width(label):
    return max(70, len(label) * 11 + 24)


def place_labels(edges, place):
    """app.js placeLabels()와 같다. 각 edge에 'label_at'과 'label_clear'(겹침 없는 자리를 찾았는지)를 채운다.
    이름표가 없는 관계(label 빈 값)는 선만 그리므로 자리를 찾지 않는다."""
    boxes = [(x - 150, y - 75, x + 150, y + 95) for x, y in place.values()]
    lines = [[_box(s) for s in _segments(e['line'])] for e in edges]
    for k, e in enumerate(edges):
        if not e['label']:
            e['label_at'], e['label_clear'] = None, True
            continue
        w = label_width(e['label'])

        def box(c):
            return (c[0] - w / 2 - 4, c[1] - 16, c[0] + w / 2 + 4, c[1] + 16)
        segs = sorted(_segments(e['line']), key=lambda s: -(abs(s[1][0] - s[0][0]) + abs(s[1][1] - s[0][1])))
        candidates = []
        for p, q in segs:
            for t in (.5, .33, .67):
                c = (p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t)
                candidates.append(c)
                if p[0] == q[0]:
                    candidates += [(c[0] + w / 2 + 10, c[1]), (c[0] - w / 2 - 10, c[1])]
        others = [b for j, group in enumerate(lines) if j != k for b in group]
        free = [c for c in candidates if not any(_hit(b, box(c)) for b in boxes) and not any(_hit(b, box(c)) for b in others)]
        pick = free[0] if free else next((c for c in candidates if not any(_hit(b, box(c)) for b in boxes)), candidates[0])
        e['label_at'], e['label_clear'] = pick, bool(free)
        boxes.append(box(pick))
    return edges


def confirmed(relations):
    """길을 낼 관계: status가 없거나 confirmed인 것. proposed(확인 전)는 화면 아래 목록에만 둔다."""
    return [r for r in relations or [] if r.get('status', 'confirmed') == 'confirmed']


def analyze(data):
    """관계망을 계산하고 문제를 모은다. 돌려주는 것: (edges, problems). problem = {level, message, relation?}."""
    depts = data.get('departments', [])
    folders = {d['folder'] for d in depts}
    problems = []

    def add(level, message):
        problems.append({'level': level, 'message': message})

    # 칸
    slots = {}
    for d in depts:
        slot = d.get('slot')
        if slot is None:
            continue
        if not (isinstance(slot, list) and len(slot) == 2 and all(isinstance(v, int) for v in slot)) or not 0 <= slot[0] <= 2 or slot[1] < 0:
            add('error', f"`{d['folder']}`의 slot {slot}: [열 0~2, 행 0 이상] 정수 두 개여야 합니다")
            continue
        if tuple(slot) in slots:
            add('error', f"`{d['folder']}`와 `{slots[tuple(slot)]}`가 같은 칸 {slot}에 있습니다. 화면에서 두 연구동이 겹칩니다")
        slots[tuple(slot)] = d['folder']
    place = layout(depts)

    # 관계
    seen, edges = {}, []
    for r in confirmed(data.get('relations', [])):    # 확인 전(proposed) 관계는 길을 내지 않는다
        a, b, label = r.get('from'), r.get('to'), (r.get('label') or '').strip()
        name = f'{a} → {b}'
        if a not in folders or b not in folders:
            continue                                   # registry.validate가 오류로 알린다
        if a == b:
            add('error', f'관계 {name}: 자기 자신을 잇는 관계는 그릴 수 없습니다')
            continue
        pair = tuple(sorted((a, b)))
        if pair in seen:
            add('warning', f'관계 {name}: {seen[pair]}와 같은 두 연구동 사이의 관계입니다. 길과 선이 겹쳐 하나만 보입니다. '
                           '한 관계로 합치고 이름표에 둘 다 적으세요(예: 「사건 표·피드백」)')
            continue
        seen[pair] = name
        if len(label) > LABEL_MAX:                     # 이름표는 고를 일: 비어 있으면 선만 그린다
            add('warning', f'관계 {name}: 이름표 「{label}」가 {len(label)}자입니다. {LABEL_MAX}자 이하로 줄이세요(길 사이 틈을 넘어 연구동을 가립니다)')
        points = route(place[a], place[b])
        edges.append({'from': a, 'to': b, 'label': label, 'name': name, 'road': points, 'line': trimmed(points)})

    # 길이 다른 연구동 밑을 지나는지
    for e in edges:
        for seg in _segments(e['road']):
            for folder, center in place.items():
                if folder in (e['from'], e['to']):
                    continue
                if _hit(_box(seg, 0), _panel(center, -2)):
                    add('error', f"관계 {e['name']}: 길이 `{folder}` 연구동 밑을 지납니다")
    # 두 길이 같은 틈을 겹쳐 지나는지(같은 직선 위에서 구간이 겹침)
    for e, f in itertools.combinations(edges, 2):
        if {e['from'], e['to']} & {f['from'], f['to']}:
            shared_end = True
        else:
            shared_end = False
        for s in _segments(e['road']):
            for t in _segments(f['road']):
                if _collinear_overlap(s, t) > (60 if shared_end else 0):
                    add('warning', f"관계 {e['name']}와 {f['name']}: 두 길이 같은 틈을 겹쳐 지나 어느 선이 어디로 가는지 구분하기 어렵습니다")
                    break
            else:
                continue
            break
    # 이름표
    place_labels(edges, place)
    for e in edges:
        if not e['label_clear']:
            add('warning', f"관계 {e['name']}: 이름표 「{e['label']}」를 다른 선·이름표와 겹치지 않게 둘 자리가 없습니다")
    # 교차(참고)
    crossings = sum(_crossings(e['line'], f['line']) for e, f in itertools.combinations(edges, 2))
    if crossings:
        add('info', f'길이 서로 {crossings}번 가로지릅니다. 관계가 있는 연구동을 이웃 칸에 두면 줄어듭니다(map-check --suggest)')
    return edges, problems


def _collinear_overlap(s, t):
    (a1, a2), (b1, b2) = s, t
    if a1[0] == a2[0] == b1[0] == b2[0]:
        lo, hi = max(min(a1[1], a2[1]), min(b1[1], b2[1])), min(max(a1[1], a2[1]), max(b1[1], b2[1]))
        return hi - lo
    if a1[1] == a2[1] == b1[1] == b2[1]:
        lo, hi = max(min(a1[0], a2[0]), min(b1[0], b2[0])), min(max(a1[0], a2[0]), max(b1[0], b2[0]))
        return hi - lo
    return 0


def _crossings(p, q):
    count = 0
    for (a1, a2) in _segments(p):
        for (b1, b2) in _segments(q):
            h, v = ((a1, a2), (b1, b2)) if a1[1] == a2[1] else ((b1, b2), (a1, a2))
            if h[0][1] != h[1][1] or v[0][0] != v[1][0]:
                continue
            x, y = v[0][0], h[0][1]
            if min(h[0][0], h[1][0]) < x < max(h[0][0], h[1][0]) and min(v[0][1], v[1][1]) < y < max(v[0][1], v[1][1]):
                count += 1
    return count


def score(problems, edges):
    weight = {'error': 100, 'warning': 10, 'info': 0}
    total = sum(weight[p['level']] for p in problems)
    total += sum(_crossings(e['line'], f['line']) for e, f in itertools.combinations(edges, 2)) * 3
    total += sum(math.dist(a, b) for e in edges for a, b in _segments(e['road'])) / 1000
    return total


def suggest(data, limit=20000):
    """중앙·대시보드 부처는 지금 칸에 두고, 나머지 연구동을 빈 칸에 바꿔 넣어 문제가 가장 적은 배치를 찾는다."""
    depts = [dict(d) for d in data.get('departments', [])]
    place = layout(depts)
    fixed = [d for d in depts if d.get('kind') in ('central', 'dashboard')]
    movable = [d for d in depts if d.get('kind') not in ('central', 'dashboard')]
    pos_of = {d['folder']: ((place[d['folder']][0] - 230) // 490, (place[d['folder']][1] - TOP_Y) // ROW_STEP) for d in depts}
    taken = {pos_of[d['folder']] for d in fixed}
    rows = max(2, math.ceil((len(depts) + 1) / 3))
    choices = [s for s in [(c, r) for r in range(rows) for c in range(3)] if s not in taken]
    best_data, best_score, tried = None, None, 0
    current = dict(data, departments=[dict(d, slot=list(pos_of[d['folder']])) for d in depts])
    best_score = score(*reversed(analyze(current)))
    best_data = current
    for perm in itertools.permutations(choices, len(movable)):
        tried += 1
        if tried > limit:
            break
        trial = dict(data, departments=[dict(d, slot=list(pos_of[d['folder']])) for d in fixed]
                     + [dict(d, slot=list(p)) for d, p in zip(movable, perm)])
        edges, problems = analyze(trial)
        s = score(problems, edges)
        if s < best_score - 1e-9:
            best_score, best_data = s, trial
    return best_data, best_score


def check(root=None):
    """registry 형식의 점검 결과(check_all에 합친다)."""
    data = registry.load(root)
    _, problems = analyze(data)
    return [{'department': '', 'level': 'error' if p['level'] == 'error' else 'warning', 'path': registry.REGISTRY,
             'rule': 'campus_map', 'message': '관계망: ' + p['message']} for p in problems if p['level'] != 'info']

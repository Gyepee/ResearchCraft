"""석호 연구 도시 화면(lagoon 스킨). 안내: researchcraft/docs/guide_lagoon_skin.md

기본 대시보드에 지도만 바꿔 끼운다. 쓰는 것은 대시보드 부처의 outputs/lagoon_map/layout.json(건물 자리와 건설 계획)뿐이다.
"""
from __future__ import annotations

import json
import math
import re
import secrets
from pathlib import Path

from . import registry

SKIN = 'lagoon'
FOLDER, LOOK = re.compile(r'[A-Z][A-Za-z0-9]{1,40}'), re.compile(r'[a-z][a-z_]{1,40}')
HEAD = '<link rel="stylesheet" href="/static/lagoon/lagoon.css"><link rel="stylesheet" href="/static/lagoon/theme.css">\n<main'
TAIL = '\n<script src="/static/lagoon/lagoon.js"></script><script src="/static/lagoon/bridge.js"></script>\n'


def page(static):
    """기본 화면에 지도 스타일과 연결 코드를 더한다."""
    text = (Path(static) / 'index.html').read_text(encoding='utf-8')
    return text.replace('<main', HEAD, 1).replace('<a href="/lagoon">석호 도시 ↗</a>', '<a href="/classic">기본 화면 ↗</a>') + TAIL


def path(root):
    return Path(root) / registry.dashboard_owner(registry.load(root)) / 'outputs' / 'lagoon_map' / 'layout.json'


def load(root):
    file = path(root)
    return json.loads(file.read_text(encoding='utf-8')) if file.is_file() else None


def clean(data):
    """화면이 보낸 배치에서 아는 값만 남긴다."""
    def spot(s):
        out = {k: float(s[k]) for k in 'xyw'}
        if not all(math.isfinite(v) for v in out.values()) or not (0 <= out['x'] <= 100 and 0 <= out['y'] <= 100 and 1 <= out['w'] <= 35):
            raise ValueError('배치 좌표가 지도를 벗어났습니다')
        return {k: round(v, 2) for k, v in out.items()}

    def name(value, pattern):
        if not pattern.fullmatch(str(value)):
            raise ValueError('배치에 알 수 없는 이름이 있습니다')
        return value

    try:
        plans = [{**spot(p), 'id': name(p['id'], FOLDER), 'look': name(p['look'], LOOK), 'name': str(p['name'])[:40],
                  'role': str(p['role'])[:200], 'from': p.get('from') and name(p['from'], FOLDER)} for p in data['plans']]
        decor = []
        for item in data['decor']:
            at = spot(dict(zip('xyw', item[1:4])))
            decor.append([name(item[0], LOOK), at['x'], at['y'], at['w']] + ([1] if len(item) > 4 and item[4] else []))
        buildings = {name(k, FOLDER): {**spot(v), 'look': name(v['look'], LOOK)} for k, v in data['buildings'].items()}
    except (KeyError, IndexError, TypeError, AttributeError) as exc:
        raise ValueError(f'배치 형식이 맞지 않습니다: {exc}')
    if len(plans) > 60 or len(decor) > 60 or len(buildings) > 200:
        raise ValueError('배치 항목이 너무 많습니다')
    return {'buildings': buildings, 'decor': decor, 'plans': plans}


def save(root, data):
    out, file = clean(data), path(root)
    file.parent.mkdir(parents=True, exist_ok=True)
    tmp = file.with_name(f'layout.{secrets.token_hex(4)}.tmp')
    tmp.write_text(json.dumps(out, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')
    tmp.replace(file)
    return out

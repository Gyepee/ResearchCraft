"""연구단지 등록부(campus.json)를 읽는다.

부처의 수·이름·관계는 연구자가 campus.json에서 정한다. 화면과 점검은 이 파일만 보고 부처를 찾는다.
"""
from __future__ import annotations

import json
import os
import re
from pathlib import Path

ROOT = Path(os.environ.get('CAMPUS_ROOT') or Path(__file__).resolve().parents[2])
REGISTRY = 'campus.json'
FOLDER_NAME = re.compile(r'^[A-Z][A-Za-z0-9]+$')
RELATION_KINDS = ('flow', 'reference')
RELATION_STATUSES = {'confirmed', 'proposed'}


def root():
    return Path(os.environ.get('CAMPUS_ROOT') or ROOT)


def load(base=None):
    base = Path(base or root())
    data = json.loads((base / REGISTRY).read_text(encoding='utf-8'))
    problems = validate(data, base)
    errors = [p for p in problems if p['level'] == 'error']
    if errors:
        raise ValueError('campus.json 오류: ' + '; '.join(p['message'] for p in errors))
    return data


def validate(data, base):
    problems = []

    def add(message, level='error'):
        problems.append({'department': '', 'level': level, 'path': REGISTRY, 'rule': 'registry', 'message': message})

    folders = [d.get('folder') for d in data.get('departments', [])]
    if len(folders) != len(set(folders)):
        add('같은 부처 폴더가 두 번 등록됐습니다')
    centrals = [d for d in data.get('departments', []) if d.get('kind') == 'central']
    if len(centrals) != 1:
        add('중앙 부처(kind: central)는 정확히 하나여야 합니다')
    if len([d for d in data.get('departments', []) if d.get('kind') == 'dashboard']) != 1:
        add('대시보드 부처(kind: dashboard)는 정확히 하나여야 합니다')
    for dept in data.get('departments', []):
        folder = dept.get('folder') or ''
        if not FOLDER_NAME.match(folder):
            add(f'부처 폴더 이름 `{folder}`: 대문자로 시작하는 영문·숫자 한 덩어리(예: `DataGovernance`)여야 합니다')
        elif not (base / folder).is_dir():
            add(f'등록된 부처 폴더 `{folder}`가 없습니다')
        if not dept.get('label') or not dept.get('role'):
            add(f'`{folder}`: label(화면 이름)과 role(한 줄 역할)이 필요합니다')
    if data.get('map_theme', 'lawn') not in ('lawn', 'station'):
        add('map_theme은 lawn(잔디밭) 또는 station(우주 정거장)입니다')
    if data.get('skin', 'classic') not in ('classic', 'abyss_station', 'lagoon'):
        add('skin은 classic(기본 대시보드), abyss_station(픽셀 우주정거장) 또는 lagoon(석호 연구 도시)입니다')
    port = data.get('dashboard_port', 8780)
    if not isinstance(port, int) or not 1024 <= port <= 65535:
        add('dashboard_port는 1024~65535 사이의 정수입니다')
    known = set(folders)
    for rel in data.get('relations', []):
        if rel.get('from') not in known or rel.get('to') not in known:
            add(f"관계 {rel.get('from')} → {rel.get('to')}: 등록되지 않은 부처입니다")
        if rel.get('kind') not in RELATION_KINDS:
            add(f"관계 {rel.get('from')} → {rel.get('to')}: kind는 flow 또는 reference입니다")
        if rel.get('status', 'confirmed') not in RELATION_STATUSES:
            add(f"관계 {rel.get('from')} → {rel.get('to')}: status는 confirmed(확인됨, 길을 냄) 또는 proposed(확인 전, 길을 내지 않음)입니다")
    for child in sorted(base.iterdir()) if base.is_dir() else []:
        if child.is_dir() and (child / 'AGENTS.md').is_file() and child.name not in known:
            add(f'`{child.name}`에 AGENTS.md가 있지만 campus.json에 등록되지 않았습니다', 'warning')
    return problems


def departments(data=None):
    data = data or load()
    return [d['folder'] for d in data['departments']]


def central(data=None):
    data = data or load()
    return next(d['folder'] for d in data['departments'] if d.get('kind') == 'central')


def dashboard_owner(data=None):
    """대시보드와 판단 기록을 소유한 부처. 기본은 kind가 dashboard인 부처다."""
    data = data or load()
    return next(d['folder'] for d in data['departments'] if d.get('kind') == 'dashboard')


def save(data, base=None):
    base = Path(base or root())
    path = base / REGISTRY
    tmp = path.with_suffix('.json.tmp')
    tmp.write_text(json.dumps(data, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    tmp.replace(path)

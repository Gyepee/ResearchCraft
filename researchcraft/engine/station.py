"""픽셀 우주정거장 화면(ABYSS Station 스킨)의 자료. 안내: researchcraft/docs/guide_station_skin.md

campus.json의 `skin`이 `abyss_station`이면 첫 화면이 된다. 연구 내용은 이 파일에 두지 않는다. 등록부와
중앙 부처 docs/의 표만 읽고, 표가 없으면 그 칸을 비워 둔다. 쓰는 것은 연구자가 누른 질문 우선순위뿐이다.
"""
from __future__ import annotations

import csv
import os
import re
from pathlib import Path

from . import registry, reviews

SKIN = 'abyss_station'
PLACES = ('observatory', 'dnalab', 'dome', 'hangar')      # 모듈 연구동이 들어갈 건물(중앙·대시보드 건물은 고정)
PRIORITIES = ('high', 'medium', 'low', 'parked')
MAX_TEXT = 256000
SLURM_NAME = re.compile(r'^[A-Za-z0-9_][A-Za-z0-9_.-]*$')


def safe_text(root, path):
    """연구단지 안의 작은 글 파일만 읽는다. 링크와 상위 경로 탈출은 막는다."""
    path, root = Path(path), Path(root).resolve()
    if path.is_symlink() or not path.is_file() or path.stat().st_size > MAX_TEXT:
        raise OSError(f'읽을 수 없는 파일: {path.name}')
    path.resolve().relative_to(root)
    return path.read_text(encoding='utf-8')


def table(root, name):
    """중앙 부처 docs/의 표. 없거나 읽지 못하면 None."""
    path = Path(root) / registry.central(registry.load(root)) / 'docs' / name
    try:
        return list(csv.DictReader(safe_text(root, path).splitlines(),
                                   delimiter='\t' if name.endswith('.tsv') else ','))
    except (OSError, ValueError, csv.Error):
        return None


def places(data):
    """건물 → 부처. `station.places`에 적은 것을 먼저 쓰고, 남은 건물은 등록 순서로 채운다."""
    modules = [d['folder'] for d in data['departments'] if d.get('kind') not in ('central', 'dashboard')]
    chosen = (data.get('station') or {}).get('places') or {}
    out = {p: chosen[p] for p in PLACES if chosen.get(p) in modules}
    rest = [m for m in modules if m not in out.values()]
    for place in PLACES:
        if place not in out:
            out[place] = rest.pop(0) if rest else None
    return {'headquarters': registry.central(data), 'server': registry.dashboard_owner(data), **out}


def reports(root, data):
    """`station.reports`에 연구자가 적은 보고서만 읽는다: {id, title, department, path}."""
    from .server import allowed_file
    known, out = registry.departments(data), []
    for item in (data.get('station') or {}).get('reports') or []:
        path = allowed_file(root, known, str(item.get('path') or ''))
        try:
            body = safe_text(root, path) if path else None
        except (OSError, ValueError):
            body = None
        out.append({'id': str(item.get('id')), 'title': item.get('title') or str(item.get('id')),
                    'dept': item.get('department'), 'file': item.get('path'), 'body': body})
    return out


def slurm(data):
    """`station.slurm`이 있을 때만 전산시설이 Slurm을 조회한다."""
    conf = (data.get('station') or {}).get('slurm')
    if not conf:
        return None
    out = {'qos': str(conf.get('qos', 'normal')), 'partition': str(conf.get('partition', '')),
           'job_cpu': int(conf.get('job_cpu', 1)), 'job_ram_gib': float(conf.get('job_ram_gib', 4))}
    if not all(SLURM_NAME.match(out[k]) for k in ('qos', 'partition')) or out['job_cpu'] < 1 or out['job_ram_gib'] <= 0:
        raise ValueError('station.slurm: qos·partition 이름과 양수 job_cpu·job_ram_gib가 필요합니다')
    return out


def brief(root):
    root = Path(root).resolve()
    data = registry.load(root)
    conf = data.get('station') or {}
    return {'name': conf.get('name') or data.get('campus_name') or 'ABYSS',
            'greeting': conf.get('greeting') or '어서 와요!',
            'departments': [{k: d.get(k) for k in ('folder', 'label', 'role', 'kind')} for d in data['departments']],
            'places': places(data), 'reports': reports(root, data), 'slurm': slurm(data),
            'hypotheses': table(root, 'research_hypotheses.csv'),
            'questions': table(root, 'questions_station.tsv'),
            'portfolio': table(root, 'portfolio.tsv'),
            'history': table(root, 'portfolio_history.tsv'),
            'context': table(root, 'hypothesis_context.tsv'),
            'assessments': table(root, 'hypothesis_evidence.tsv'),
            'priorities': priorities(root), 'at': reviews.now()}


def priorities(root, change=None):
    """질문 우선순위. 판단 기록과 따로 `<중앙 부처>/outputs/question_priorities.tsv`에 추가만 한다."""
    import fcntl
    root = Path(root).resolve()
    folder = root / registry.central(registry.load(root)) / 'outputs'
    path = folder / 'question_priorities.tsv'
    if path.is_symlink() or folder.resolve() != folder:
        raise ValueError('우선순위 기록 경로가 안전하지 않습니다')
    if change is None and not path.exists():
        return {}
    if change is not None:
        ids = {r.get('id') for r in table(root, 'questions_station.tsv') or []}
        if not isinstance(change, dict) or change.get('id') not in ids \
                or change.get('priority') not in PRIORITIES + ('reset',):
            raise ValueError('등록되지 않은 질문이거나 우선순위 값이 아닙니다')
        folder.mkdir(exist_ok=True)
    flags = os.O_NOFOLLOW | (os.O_RDONLY if change is None else os.O_RDWR | os.O_CREAT | os.O_APPEND)
    with os.fdopen(os.open(path, flags, 0o600), 'r' if change is None else 'a+', encoding='utf-8') as handle:
        fcntl.flock(handle, fcntl.LOCK_SH if change is None else fcntl.LOCK_EX)
        handle.seek(0)
        values = {row[1]: row[2] for row in csv.reader(handle, delimiter='\t') if len(row) == 3}
        if change is not None:
            if change.get('previous') != values.get(change['id']):
                raise ValueError('우선순위가 바뀌었습니다. 새로고침 뒤 다시 고르세요')
            values[change['id']] = change['priority']
            print(reviews.now(), change['id'], change['priority'], sep='\t', file=handle, flush=True)
        return values

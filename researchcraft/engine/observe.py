"""워크스페이스 관측: 부처별 파일 수·용량의 추이와 문서(md) 변경을 쌓는다.

관측은 분석을 실행하지 않는다. 파일 경로·크기·수정 시각만 본다. 작성자나 변경 이유는 추정하지 않는다.
관측 끝에 규약 점검 카드(`naming_check`)를 부처마다 한 장씩 다시 쓴다.
"""
from __future__ import annotations

import json
from collections import Counter
from pathlib import Path

from . import cards, checks, registry, reviews

SKIP = checks.SKIP_DIRS | {'review_records', 'observations'}
HISTORY_LIMIT = 5000


def folder(root, owner):
    return Path(root) / owner / 'outputs' / 'observations'


def measure(root, dept):
    base = Path(root) / dept
    files = size = 0
    by_folder, docs = Counter(), {}
    for path in base.rglob('*'):
        parts = path.relative_to(base).parts
        if any(p in SKIP for p in parts) or path.is_symlink() or not path.is_file():
            continue
        stat = path.stat()
        files += 1
        size += stat.st_size
        by_folder[parts[0] if len(parts) > 1 else '(최상위)'] += 1
        if path.suffix == '.md':
            docs[path.relative_to(root).as_posix()] = {'size': stat.st_size, 'mtime_ns': stat.st_mtime_ns}
    return {'files': files, 'bytes': size, 'by_folder': dict(by_folder)}, docs


def observe(root=None):
    root = Path(root or registry.root())
    data = registry.load(root)
    owner = registry.dashboard_owner(data)
    out = folder(root, owner)
    out.mkdir(parents=True, exist_ok=True)
    at = reviews.now()
    snapshot, documents = {'at': at, 'departments': {}}, {}
    for dept in registry.departments(data):
        stats, docs = measure(root, dept)
        snapshot['departments'][dept] = stats
        documents.update(docs)
    latest = out / 'documents_latest.json'
    changes = []
    if latest.exists():
        before = json.loads(latest.read_text(encoding='utf-8'))
        for path in sorted(before.keys() | documents.keys()):
            old, new = before.get(path), documents.get(path)
            if old == new:
                continue
            kind = 'added' if old is None else 'removed' if new is None else 'modified'
            changes.append({'at': at, 'department': path.split('/', 1)[0], 'path': path, 'kind': kind,
                            'before': old, 'after': new})
    with reviews.locked(out):
        with open(out / 'history.jsonl', 'a', encoding='utf-8') as handle:
            handle.write(json.dumps(snapshot, ensure_ascii=False) + '\n')
        if changes:
            with open(out / 'document_changes.jsonl', 'a', encoding='utf-8') as handle:
                for row in changes:
                    handle.write(json.dumps(row, ensure_ascii=False) + '\n')
        tmp = latest.with_suffix('.tmp')
        tmp.write_text(json.dumps(documents, ensure_ascii=False, indent=1), encoding='utf-8')
        tmp.replace(latest)
    written = write_check_cards(root, data, snapshot)
    return {'at': at, 'departments': len(snapshot['departments']), 'document_changes': len(changes),
            'check_cards': written}


def write_check_cards(root, data, snapshot):
    owner = registry.dashboard_owner(data)
    findings = checks.check_all(root, data)
    written = 0
    for dept in registry.departments(data):
        mine = [f for f in findings if f['department'] == dept]
        stats = snapshot['departments'][dept]
        rows = sorted(stats['by_folder'].items(), key=lambda kv: -kv[1])[:8]
        errors = sum(f['level'] == 'error' for f in mine)
        figure = cards.bar_chart_svg(f'{dept} · 폴더별 파일 수', rows, '개')
        lines = [f"[{'오류' if f['level'] == 'error' else '주의'}] {f['path']} · {f['message']}" for f in mine[:40]]
        if len(mine) > 40:
            lines.append(f'외 {len(mine) - 40}건 · `python researchcraft/campus.py check --department {dept}`')
        cards.write_card(
            root, owner, 'naming_check', {'subject_id': dept, 'item_id': 'naming-check'},
            'needs_review' if mine else 'complete', department=dept,
            title='규약 점검: ' + ('문제 후보 %d건' % len(mine) if mine else '문제 없음'),
            review={'issue': 'convention_findings', 'reasons': lines[:3] or ['규약 점검 후보'],
                    'actions': ['hold']} if mine else None,
            figure=figure, figure_name='card.svg',
            summary=[{'label': '파일', 'value': stats['files'], 'unit': '개'},
                     {'label': '오류', 'value': errors, 'unit': '건'},
                     {'label': '주의', 'value': len(mine) - errors, 'unit': '건'}],
            details=lines or ['폴더 구조·파일 이름·md 제목·온톨로지 규약에 맞습니다.'],
            parameters={'점검 도구': 'researchcraft/engine/checks.py'},
            source=[f'{dept}/'])
        written += 1
    return written


def read_history(root, owner, limit=HISTORY_LIMIT):
    path = folder(root, owner) / 'history.jsonl'
    if not path.exists():
        return []
    lines = path.read_text(encoding='utf-8').splitlines()[-limit:]
    return [json.loads(line) for line in lines if line.strip()]


def read_changes(root, owner, limit=200):
    path = folder(root, owner) / 'document_changes.jsonl'
    if not path.exists():
        return []
    rows = [json.loads(line) for line in path.read_text(encoding='utf-8').splitlines() if line.strip()]
    return list(reversed(rows[-limit:]))

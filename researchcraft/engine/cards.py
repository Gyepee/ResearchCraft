"""검토 카드 쓰기·읽기. 규격: researchcraft/docs/contract_dashboard_cards.md

카드 생산자(각 부처의 코드)는 write_card 하나로 카드를 쓴다. 화면은 read_cards로만 읽는다.
카드는 기존 결과를 보여 주는 사본이다. 계산을 다시 하거나 원래 결과를 고치지 않는다.
"""
from __future__ import annotations

import json
import re
from pathlib import Path

SCHEMA = 'campus_card/1'
STATUSES = ('complete', 'needs_review')
PART = re.compile(r'^[A-Za-z0-9][A-Za-z0-9.-]*$')
TOOL = re.compile(r'^[a-z][a-z0-9]*(_[a-z0-9]+)+$')
DATE = re.compile(r'^\d{4}-\d{2}-\d{2}$')
FIGURES = ('card.png', 'card.svg')


def folder_name(identity):
    """`<subject_id>[_<date>]_<item_id>[-<condition>]`. 같은 신원이면 같은 폴더 → 다시 그리면 덮어쓴다."""
    parts = [identity.get('subject_id'), identity.get('date'), identity.get('item_id')]
    name = '_'.join(str(p) for p in parts if p)
    return name + ('-' + identity['condition'] if identity.get('condition') else '')


def validate(card):
    problems = []
    if card.get('schema') != SCHEMA:
        problems.append(f"schema는 `{SCHEMA}`여야 합니다")
    if not TOOL.match(str(card.get('tool', ''))):
        problems.append('tool은 소문자·밑줄의 두 단어 이상(예: `hypothesis_review`)이어야 합니다')
    who = card.get('identity') or {}
    for field in ('subject_id', 'item_id'):
        if not PART.match(str(who.get(field, ''))):
            problems.append(f'identity.{field}가 필요합니다(영문·숫자·점·하이픈)')
    if who.get('date') and not DATE.match(who['date']):
        problems.append('identity.date는 YYYY-MM-DD입니다')
    if who.get('condition') and not PART.match(who['condition']):
        problems.append('identity.condition은 영문·숫자·점·하이픈입니다')
    if card.get('status') not in STATUSES:
        problems.append('status는 complete 또는 needs_review입니다')
    review = card.get('review')
    if card.get('status') == 'needs_review':
        if not review or not review.get('issue') or not review.get('reasons'):
            problems.append('needs_review 카드에는 review.issue와 review.reasons가 필요합니다')
    if card.get('figure') not in (None,) + FIGURES:
        problems.append('figure는 card.png, card.svg 또는 null입니다')
    if len(card.get('summary') or []) > 3:
        problems.append('summary는 최대 3개입니다')
    return problems


def write_card(root, owner, tool, identity, status, *, department=None, title=None, review=None,
               figure=None, figure_name='card.png', summary=(), details=(), parameters=None,
               links=(), source=()):
    """카드 한 장을 쓴다. 내용이 같으면 파일을 건드리지 않는다(판이 바뀌지 않게).

    root: 연구단지 루트. owner: 카드를 만든 부처 폴더(카드가 놓이는 곳).
    department: 카드가 보일 연구동(기본은 owner). figure: 그림 바이트(그 대상 하나만).
    반환: 카드 폴더 경로.
    """
    card = {
        'schema': SCHEMA,
        'department': department or owner,
        'tool': tool,
        'identity': {k: v for k, v in identity.items() if v not in (None, '')},
        'status': status,
        'title': title,
        'review': review if status == 'needs_review' else None,
        'figure': figure_name if figure is not None else None,
        'summary': [dict(s) for s in summary],
        'details': list(details),
        'parameters': dict(parameters or {}),
        'links': [dict(item) for item in links],
        'source': list(source),
        'evidence': evidence(root, source),
    }
    problems = validate(card)
    if problems:
        raise ValueError('카드 규격 오류: ' + '; '.join(problems))
    folder = Path(root) / owner / 'outputs' / 'dashboard_cards' / tool / folder_name(card['identity'])
    folder.mkdir(parents=True, exist_ok=True)
    if figure is not None:
        _write_if_changed(folder / figure_name, figure)
        for other in FIGURES:
            if other != figure_name and (folder / other).exists():
                (folder / other).unlink()
    text = json.dumps(card, ensure_ascii=False, indent=2) + '\n'
    _write_if_changed(folder / 'card.json', text.encode('utf-8'))
    return folder


def _write_if_changed(path, data):
    if path.exists() and path.read_bytes() == data:
        return False
    tmp = path.with_name(path.name + '.tmp')
    tmp.write_bytes(data)
    tmp.replace(path)
    return True


def evidence(root, source):
    """근거 파일의 판(크기·수정 시각). 폴더는 기록하지 않는다. 카드를 쓴 뒤 근거가 바뀌었는지 보는 데 쓴다."""
    out = {}
    for rel in source:
        path = Path(root) / rel
        if path.is_file():
            out[rel] = revision(path)
    return out


def evidence_changed(root, card):
    """카드를 쓴 뒤 바뀌거나 사라진 근거 파일 목록."""
    changed = []
    for rel, recorded in (card.get('evidence') or {}).items():
        path = Path(root) / rel
        if not path.is_file() or revision(path) != recorded:
            changed.append(rel)
    return changed


def card_files(root, departments):
    root = Path(root)
    for dept in departments:
        for path in sorted((root / dept / 'outputs' / 'dashboard_cards').glob('*/*/card.json')):
            if any(p.is_symlink() for p in (path, path.parent, path.parent.parent)):
                continue
            yield dept, path


def revision(path):
    """카드 판: 파일 크기와 수정 시각. 내용의 암호학적 증명이 아니다."""
    stat = Path(path).stat()
    return f'{stat.st_mtime_ns}:{stat.st_size}'


def read_cards(root, departments):
    """(cards, errors). 각 카드에 key·owner·folder·revision을 붙인다."""
    root = Path(root)
    cards, errors = [], []
    known = set(departments)
    for owner, path in card_files(root, departments):
        rel = path.parent.relative_to(root).as_posix()
        try:
            card = json.loads(path.read_text(encoding='utf-8'))
            problems = validate(card)
            if card.get('department') not in known:
                problems.append(f"등록되지 않은 연구동 `{card.get('department')}`")
            if problems:
                raise ValueError('; '.join(problems))
            card.update(key='card:' + rel, owner=owner, folder=rel, revision=revision(path),
                        evidence_changed=evidence_changed(root, card))
            cards.append(card)
        except (OSError, ValueError, TypeError, AttributeError) as exc:
            errors.append({'path': rel + '/card.json', 'error': str(exc)})
    return cards, errors


def bar_chart_svg(title, rows, unit=''):
    """외부 라이브러리 없이 막대그래프 SVG를 만든다. rows: [(이름, 값)]."""
    from html import escape
    width, bar_h, gap, left = 480, 22, 10, 150
    height = 46 + len(rows) * (bar_h + gap)
    top = max([v for _, v in rows] + [1])
    parts = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}" '
             'font-family="Noto Sans KR, Malgun Gothic, Apple SD Gothic Neo, NanumGothic, sans-serif" font-size="13">',
             f'<rect width="{width}" height="{height}" fill="#fffefa"/>',
             f'<text x="16" y="26" font-size="15" font-weight="700" fill="#263f39">{escape(title)}</text>']
    for i, (name, value) in enumerate(rows):
        y = 42 + i * (bar_h + gap)
        w = int((width - left - 70) * value / top)
        parts.append(f'<text x="{left - 8}" y="{y + 16}" text-anchor="end" fill="#3a554b">{escape(str(name))}</text>')
        parts.append(f'<rect x="{left}" y="{y}" width="{max(w, 2)}" height="{bar_h}" rx="4" fill="#6c9578"/>')
        parts.append(f'<text x="{left + max(w, 2) + 6}" y="{y + 16}" fill="#263f39">{value:,}{escape(unit)}</text>')
    parts.append('</svg>')
    return '\n'.join(parts).encode('utf-8')

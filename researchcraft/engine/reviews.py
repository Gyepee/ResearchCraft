"""사람의 판단과 에이전트의 처리 기록. 카드 파일은 고치지 않고 따로 쌓는다(추가만, 덮어쓰기 없음).

판단은 카드의 특정 판(revision)에 붙는다. 카드가 다시 쓰이면 이전 판단은 이전 판의 기록이 되고
카드는 새 상태(생성 완료 또는 검토 필요)로 돌아간다.
"""
from __future__ import annotations

import fcntl
import json
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path

DECISIONS = 'decisions.jsonl'
FOLLOWUPS = 'followups.jsonl'
FOLLOWUP_STATUSES = ('resolved', 'needs_user')
MAX_BATCH = 200
WORDS = {'comment': '판단', 'hold': '보류', 'approve': '승인', 'reject': '반려'}


def now():
    return datetime.now(timezone.utc).astimezone().isoformat(timespec='seconds')


def records_dir(root, owner):
    return Path(root) / owner / 'outputs' / 'review_records'


@contextmanager
def locked(folder):
    folder.mkdir(parents=True, exist_ok=True)
    with open(folder / '.lock', 'w') as handle:
        fcntl.flock(handle, fcntl.LOCK_EX)
        yield


def _read(path):
    if not path.exists():
        return []
    return [json.loads(line) for line in path.read_text(encoding='utf-8').splitlines() if line.strip()]


def _append(path, rows):
    with open(path, 'a', encoding='utf-8') as handle:
        for row in rows:
            handle.write(json.dumps(row, ensure_ascii=False) + '\n')


def history(root, owner):
    folder = records_dir(root, owner)
    decisions, followups = {}, {}
    for row in _read(folder / DECISIONS):
        decisions.setdefault(row['key'], []).append(row)
    for row in _read(folder / FOLLOWUPS):
        followups.setdefault(row['key'], []).append(row)
    return decisions, followups


def card_state(card, decisions, followups):
    """화면·CLI가 같은 기준으로 쓰는 카드 상태.

    state: complete | needs_review | handled(처리 대기) | resolved(처리 끝난 검토 카드: 목록에서 뺌)
    """
    rows = decisions.get(card['key'], [])
    latest = rows[-1] if rows else None
    current = latest if latest and latest['revision'] == card['revision'] else None
    answer = None
    if current:
        answer = next((f for f in reversed(followups.get(card['key'], []))
                       if f['decision_at'] == current['at']), None)
    base = card['status']
    if current and not answer:
        state = 'handled'
    elif current and answer['status'] == 'needs_user':
        state = 'handled'
    elif current and answer['status'] == 'resolved':
        state = 'resolved' if base == 'needs_review' else 'complete'
    else:
        state = base
    return {
        'state': state,
        'decision': current,
        'answer': answer,
        'stale_decision': bool(latest and not current),
        'previous_decisions': len(rows) - (1 if current else 0),
    }


def save_decision(root, owner, cards_by_key, items, decision, note, reviewer='사용자'):
    """items: [{key, revision}]. 하나라도 판이 다르면 아무것도 저장하지 않는다."""
    note = (note or '').strip()
    if not 1 <= len(note) <= 4000:
        raise ValueError('판단 근거를 1~4000자로 적어 주세요')
    if not items or len(items) > MAX_BATCH:
        raise ValueError(f'한 번에 1~{MAX_BATCH}장까지 저장합니다')
    for item in items:
        card = cards_by_key.get(item.get('key'))
        if card is None:
            raise ValueError(f"카드가 없습니다: {item.get('key')}")
        if card['revision'] != item.get('revision'):
            raise ValueError('카드 근거가 바뀌었습니다. 새로고침 뒤 현재 판을 확인하세요: ' + card['key'])
        if card.get('evidence_changed'):
            raise ValueError('카드 근거가 바뀌었습니다(카드를 쓴 뒤 근거 파일 변경). 카드를 다시 쓴 뒤 판단하세요: '
                             + ', '.join(card['evidence_changed']))
        allowed = {'comment'} | set((card.get('review') or {}).get('actions') or [])
        if decision not in allowed:
            raise ValueError(f'이 카드에서 허용하지 않는 판단: {decision}')
    at = now()
    rows = [{'key': i['key'], 'revision': i['revision'], 'decision': decision, 'note': note,
             'reviewer': reviewer, 'at': at} for i in items]
    folder = records_dir(root, owner)
    with locked(folder):
        _append(folder / DECISIONS, rows)
    return {'saved': len(rows), 'at': at}


def resolve(root, owner, cards_by_key, keys, status, summary, report=None, agent='에이전트'):
    """에이전트 처리 기록. 카드의 마지막(현재 판) 판단에 붙는다."""
    if status not in FOLLOWUP_STATUSES:
        raise ValueError('status는 resolved 또는 needs_user입니다')
    if not (summary or '').strip():
        raise ValueError('--summary가 필요합니다')
    decisions, _ = history(root, owner)
    rows, at = [], now()
    for key in keys:
        card = cards_by_key.get(key)
        latest = (decisions.get(key) or [None])[-1]
        if card is None or latest is None:
            raise ValueError(f'판단이 없는 카드입니다: {key}')
        if latest['revision'] != card['revision']:
            raise ValueError(f'마지막 판단이 이전 판에 붙어 있습니다(카드가 이미 다시 쓰임): {key}')
        rows.append({'key': key, 'decision_at': latest['at'], 'status': status, 'summary': summary.strip(),
                     'report': report, 'agent': agent, 'at': at})
    folder = records_dir(root, owner)
    with locked(folder):
        _append(folder / FOLLOWUPS, rows)
    return {'recorded': len(rows), 'at': at}

#!/usr/bin/env python3
"""중앙 부처의 준비 상태와 가설·프로토콜 표를 검토 카드로 올린다.

- 건설 단계 카드(「건설 1/8 · 연구 목적」…): guide_research_direction.md 「현재 상태」 표를 위에서부터 한 단계씩.
  확정·보류한 단계는 「생성 완료」, 지금 단계 하나만 「검토 필요」(questions_campus_setup.md의 그 단계 질문),
  다음 단계는 아직 올리지 않는다. 연구자와 차례대로 건설하도록 돕는다.
- 가설·프로토콜: 초안(draft) → 「검토 필요」 카드(판단: 메모·승인·보류), 그 밖의 상태 → 「생성 완료」 카드.
표는 고치지 않는다. 승인 판단을 받으면 중앙 부처 에이전트가 표를 고친 뒤 이 스크립트를 다시 돌린다.

    python Central/scripts/write_direction_cards.py
"""
import csv
import re
import shutil
import sys
from pathlib import Path

DEPT_DIR = Path(__file__).resolve().parents[1]
ROOT = DEPT_DIR.parent
sys.path.insert(0, str(ROOT / 'researchcraft'))
from engine.cards import folder_name, write_card  # noqa: E402

DEPT = DEPT_DIR.name
TOOL = 'direction_review'
TABLES = (
    ('research_hypotheses.csv', 'hypothesis_id', 'hypothesis', '가설', 'statement'),
    ('research_protocols.csv', 'protocol_id', 'protocol', '프로토콜', 'title'),
)


# 건설 단계: 「현재 상태」 표의 행 → 그 단계에서 물을 열린 결정 번호(questions_campus_setup.md)와 한 줄 안내.
STEPS = (
    ('연구 목적', (1, 2), '무엇을 말할 수 있으면 성공인지부터 정하면, 뒤의 모든 단계가 이것을 기준으로 삼습니다.'),
    ('핵심 질문', (3,), '질문마다 답이 되는 측정·비교를 함께 적습니다.'),
    ('용어', (4,), '자주 쓸 말의 뜻을 먼저 맞춰 두면 연구동마다 다르게 부르지 않습니다.'),
    ('가설', (5,), '아직 없으면 「탐색 단계」로 두고 넘어가도 됩니다(상태를 보류로).'),
    ('프로토콜', (6, 7), '실험 방법(조건·절차·표본·일정)의 원본은 중앙 부처 하나입니다.'),
    ('부처 구성', (8, 9, 10, 11), '연구동은 필요한 만큼 적게 시작합니다. 한 연구동의 일이 커지면 그 안에서 모듈로 나누고, '
                                  '더 커지면 그때 독립 연구동으로 쪼갭니다.'),
    ('관계·배경', (12, 13), '연구자가 확인한 관계만 길로 그립니다. 확실하지 않으면 길을 내지 않고 「확인 전」으로 둡니다.'),
    ('운영', (14, 15, 16, 17), '정기 관측·에이전트 담당·외부 쓰기 승인처럼 연구단지를 굴리는 방식입니다.'),
)
STEP_TOOL = 'central_setup'


def setup_status():
    """「현재 상태」 표의 행: {항목: 상태}."""
    text = (DEPT_DIR / 'docs' / 'guide_research_direction.md').read_text(encoding='utf-8')
    rows, inside = {}, False
    for line in text.splitlines():
        if line.startswith('## '):
            inside = line.strip() == '## 현재 상태'
            continue
        if inside and line.startswith('|') and not line.startswith('|---'):
            cells = [c.strip() for c in line.strip('|').split('|')]
            if len(cells) >= 3 and cells[0] != '항목':
                rows[cells[0]] = cells[-1]
    return rows


def setup_questions():
    """questions_campus_setup.md의 번호 붙은 질문: {번호: 문장(링크는 글자만)}."""
    text = (DEPT_DIR / 'docs' / 'questions_campus_setup.md').read_text(encoding='utf-8')
    found = {}
    for line in text.splitlines():
        m = re.match(r'^(\d+)\. (.+)$', line.strip())
        if m:
            found[int(m.group(1))] = re.sub(r'\[([^\]]+)\]\([^)]*\)', r'\1', m.group(2))
    return found


def step_state(state):
    if state.startswith('확정'):
        return 'done'
    if state.startswith('보류'):
        return 'held'
    return 'open'


def write_setup_cards():
    """건설 단계 카드: 끝난(확정·보류) 단계는 생성 완료, 지금 단계 하나만 검토 필요, 다음 단계는 아직 올리지 않는다."""
    rows, questions = setup_status(), setup_questions()
    total, current, written = len(STEPS), None, 0
    base = DEPT_DIR / 'outputs' / 'dashboard_cards' / STEP_TOOL
    legacy = base / 'central_setup'                    # beta.4까지의 카드 한 장
    if legacy.is_dir():
        shutil.rmtree(legacy)
    for n, (item, numbers, hint) in enumerate(STEPS, 1):
        state = rows.get(item, '미정')
        kind = step_state(state)
        identity = {'subject_id': 'build', 'item_id': f'step{n}', 'date': None}
        asked = [f'Q{q}. {questions[q]}' for q in numbers if q in questions]
        links = [{'label': '연구 방향 「현재 상태」', 'path': f'{DEPT}/docs/guide_research_direction.md'},
                 {'label': '열린 결정', 'path': f'{DEPT}/docs/questions_campus_setup.md'}]
        if current is not None:                        # 지금 단계 뒤: 아직 올리지 않는다(예전 카드는 치운다)
            stale = base / folder_name(identity)
            if stale.is_dir():
                shutil.rmtree(stale)
            continue
        if kind == 'open':
            current = n
            write_card(
                ROOT, DEPT, STEP_TOOL, identity, 'needs_review',
                title=f'건설 {n}/{total} · {item}',
                review={'issue': 'build_step_open',
                        'reasons': [hint] + asked
                        + ['답은 메모로 남기거나 에이전트에게 말하면 됩니다. 에이전트가 표와 결정 기록에 옮기고, 승인하면 확정·보류하면 이 단계를 건너뜁니다.'],
                        'actions': ['comment', 'approve', 'hold']},
                summary=[{'label': '지금 단계', 'value': n, 'unit': f'/ {total}'}],
                details=[f'지금 상태: {state}'] + asked,
                parameters={'단계': f'{n}/{total}', '항목': item, '상태': state},
                links=links, source=[f'{DEPT}/docs/guide_research_direction.md', f'{DEPT}/docs/questions_campus_setup.md'])
        else:
            write_card(
                ROOT, DEPT, STEP_TOOL, identity, 'complete',
                title=f"건설 {n}/{total} · {item} {'확정' if kind == 'done' else '보류'}",
                summary=[{'label': '단계', 'value': n, 'unit': f'/ {total}'}],
                details=[f'상태: {state}'] + (['보류한 단계입니다. 나중에 다시 묻습니다.'] if kind == 'held' else []),
                parameters={'단계': f'{n}/{total}', '항목': item, '상태': state},
                links=links, source=[f'{DEPT}/docs/guide_research_direction.md'])
        written += 1
    return written


def main():
    written = write_setup_cards()
    for name, id_column, item, word, text_column in TABLES:
        path = DEPT_DIR / 'docs' / name
        with open(path, encoding='utf-8', newline='') as handle:
            rows = list(csv.DictReader(handle))
        for row in rows:
            draft = row['status'] == 'draft'
            details = [f'{key}: {value}' for key, value in row.items() if value and key not in (id_column, text_column)]
            write_card(
                ROOT, DEPT, TOOL,
                {'subject_id': row[id_column], 'item_id': item, 'date': row.get('decided_on') or None},
                'needs_review' if draft else 'complete',
                title=f'{word} 초안 확인' if draft else f"{word} {row['status']}",
                review={'issue': f'{item}_draft',
                        'reasons': [row[text_column], '연구자 확인 전 초안입니다. 승인하면 중앙 부처가 status를 active로 바꿉니다.'],
                        'actions': ['approve', 'hold']} if draft else None,
                summary=[{'label': word, 'value': 1, 'unit': '건'}],
                details=[row[text_column]] + details,
                parameters={'상태': row['status'], '판': row.get('version') or '-'},
                links=[{'label': name, 'path': f'{DEPT}/docs/{name}'},
                       {'label': '연구 방향', 'path': f'{DEPT}/docs/guide_research_direction.md'}],
                source=[f'{DEPT}/docs/{name}'],
            )
            written += 1
    print(f"{DEPT} 카드 {written}장(건설 단계·가설·프로토콜)")


if __name__ == '__main__':
    main()

#!/usr/bin/env python3
"""중앙 부처의 준비 상태와 가설·프로토콜 표를 검토 카드로 올린다.

- 「중앙 부처 준비」 카드 1장: guide_research_direction.md 「현재 상태」 표에 미정·예시·초안이 남아 있으면
  「검토 필요」(정할 것 목록), 모두 확정이면 「생성 완료」. 연구자에게 다음에 물을 것을 보여 준다.
- 가설·프로토콜: 초안(draft) → 「검토 필요」 카드(판단: 메모·승인·보류), 그 밖의 상태 → 「생성 완료」 카드.
표는 고치지 않는다. 승인 판단을 받으면 중앙 부처 에이전트가 표를 고친 뒤 이 스크립트를 다시 돌린다.

    python Central/scripts/write_direction_cards.py
"""
import csv
import sys
from pathlib import Path

DEPT_DIR = Path(__file__).resolve().parents[1]
ROOT = DEPT_DIR.parent
sys.path.insert(0, str(ROOT / 'researchcraft'))
from engine.cards import write_card  # noqa: E402

DEPT = DEPT_DIR.name
TOOL = 'direction_review'
TABLES = (
    ('research_hypotheses.csv', 'hypothesis_id', 'hypothesis', '가설', 'statement'),
    ('research_protocols.csv', 'protocol_id', 'protocol', '프로토콜', 'title'),
)


def setup_status():
    """「현재 상태」 표의 행: [(항목, 상태)]."""
    text = (DEPT_DIR / 'docs' / 'guide_research_direction.md').read_text(encoding='utf-8')
    rows, inside = [], False
    for line in text.splitlines():
        if line.startswith('## '):
            inside = line.strip() == '## 현재 상태'
            continue
        if inside and line.startswith('|') and not line.startswith('|---'):
            cells = [c.strip() for c in line.strip('|').split('|')]
            if len(cells) >= 3 and cells[0] != '항목':
                rows.append((cells[0], cells[-1]))
    return rows


def write_setup_card():
    rows = setup_status()
    pending = [(item, state) for item, state in rows if not state.startswith('확정')]
    done = len(rows) - len(pending)
    write_card(
        ROOT, DEPT, 'central_setup',
        {'subject_id': 'central', 'item_id': 'setup', 'date': None},
        'needs_review' if pending else 'complete',
        title=f'중앙 부처 준비 · 정할 것 {len(pending)}' if pending else '중앙 부처 준비 완료',
        review={'issue': 'central_setup_pending',
                'reasons': [f'{item}: {state}' for item, state in pending]
                + ['에이전트가 위 순서대로 질문합니다. 정해지면 연구 방향 「현재 상태」의 상태를 확정으로 바꾸고 이 카드를 다시 씁니다.'],
                'actions': ['hold']} if pending else None,
        summary=[{'label': '확정', 'value': done, 'unit': f'/ {len(rows)}'}],
        details=[f'{item} · {state}' for item, state in rows],
        links=[{'label': '연구 방향', 'path': f'{DEPT}/docs/guide_research_direction.md'},
               {'label': '열린 결정', 'path': f'{DEPT}/docs/questions_campus_setup.md'}],
        source=[f'{DEPT}/docs/guide_research_direction.md'],
    )


def main():
    write_setup_card()
    written = 1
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
    print(f'{DEPT} {TOOL} 카드 {written}장')


if __name__ == '__main__':
    main()

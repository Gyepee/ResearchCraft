#!/usr/bin/env python3
"""중앙 부처의 가설·프로토콜 표를 검토 카드로 올린다.

초안(draft) → 「검토 필요」 카드(판단: 메모·승인·보류), 그 밖의 상태 → 「생성 완료」 카드.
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


def main():
    written = 0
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

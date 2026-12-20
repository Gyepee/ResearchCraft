#!/usr/bin/env python3
"""자료 목록을 점검하고, 사람이 봐야 할 자료를 검토 카드로 올린다(목록은 고치지 않는다).

- 목록 전체 카드 1장: 열·ID 중복·상태 값 문제가 있으면 「검토 필요」, 없으면 「생성 완료」(자료 수 요약).
- qc_status가 needs_review인 자료마다 카드 1장(판단: 메모·통과·제외).
- 예시 행(qc_status example)은 카드로 올리지 않고 목록 카드에 「예시 행만 있음」으로 알린다.

    python DataLibrary/scripts/check_dataset_catalog.py
"""
import sys
from collections import Counter
from pathlib import Path

DEPT_DIR = Path(__file__).resolve().parents[1]
ROOT = DEPT_DIR.parent
sys.path.insert(0, str(ROOT / 'researchcraft'))
sys.path.insert(0, str(DEPT_DIR / 'src'))
from engine.cards import write_card  # noqa: E402
from dataset_catalog import CATALOG, ELIGIBILITY, QC_STATUS, load_catalog  # noqa: E402

DEPT = DEPT_DIR.name
TOOL = 'dataset_catalog'
REL = CATALOG.relative_to(ROOT).as_posix()


def main():
    problems = []
    try:
        rows = load_catalog()
    except ValueError as exc:
        rows, problems = [], [str(exc)]
    ids = Counter(r['dataset_id'] for r in rows)
    problems += [f'dataset_id 중복: {i}' for i, n in ids.items() if n > 1]
    for r in rows:
        if r['qc_status'] not in QC_STATUS:
            problems.append(f"{r['dataset_id']}: qc_status `{r['qc_status']}`는 계약에 없는 값")
        if r['eligibility'] not in ELIGIBILITY:
            problems.append(f"{r['dataset_id']}: eligibility `{r['eligibility']}`는 계약에 없는 값")
    real = [r for r in rows if r['qc_status'] != 'example']
    notes = problems or (['예시 행만 있습니다. 연구자와 자료 방식을 정한 뒤 실제 자료를 등록하세요.'] if not real else [])
    write_card(
        ROOT, DEPT, TOOL, {'subject_id': 'catalog', 'item_id': 'summary', 'date': None},
        'needs_review' if notes else 'complete',
        title='자료 목록 점검' if problems else ('자료 목록 비어 있음' if not real else f'자료 {len(real)}건'),
        review={'issue': 'catalog_problem' if problems else 'catalog_empty', 'reasons': notes, 'actions': ['hold']} if notes else None,
        summary=[{'label': '자료', 'value': len(real), 'unit': '건'},
                 {'label': '분석 적격', 'value': sum(r['eligibility'] == 'included' for r in real), 'unit': '건'}],
        details=[f"{k}: {v}" for k, v in sorted(Counter(r['qc_status'] for r in real).items())],
        links=[{'label': '자료 목록', 'path': REL}, {'label': '목록 계약', 'path': f'{DEPT}/docs/contract_dataset_catalog.md'}],
        source=[REL],
    )
    written = 1
    for r in real:
        if r['qc_status'] != 'needs_review':
            continue
        write_card(
            ROOT, DEPT, TOOL, {'subject_id': r['subject_id'], 'date': r['date'] or None, 'item_id': r['item_id'] or r['dataset_id']},
            'needs_review', title=f"자료 확인 · {r['kind']}",
            review={'issue': 'dataset_qc', 'reasons': [r['note'] or '품질 확인이 필요한 자료입니다.'], 'actions': ['approve', 'reject', 'hold']},
            details=[f"{k}: {v}" for k, v in r.items() if v],
            parameters={'판': r['version'], '형식': r['format']},
            links=[{'label': '자료 목록', 'path': REL}], source=[REL],
        )
        written += 1
    print(f'{DEPT} {TOOL} 카드 {written}장 · 문제 {len(problems)}건')


if __name__ == '__main__':
    main()

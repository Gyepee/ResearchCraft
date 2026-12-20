"""데이터 라이브러리 자료 목록(docs/dataset_catalog.csv) 읽기. 다른 연구동은 이것으로 자료를 찾는다.

    import sys; sys.path.insert(0, 'DataLibrary/src')
    from dataset_catalog import load_catalog, find_datasets
    rows = find_datasets(subject_id='S01', eligibility='included')

목록 형식: DataLibrary/docs/contract_dataset_catalog.md. 자료 자체를 읽는 함수는 자료 방식이 정해지면
이 폴더에 형식별로 더한다(README 「자료 방식별 짓기」).
"""
import csv
from pathlib import Path

CATALOG = Path(__file__).resolve().parents[1] / 'docs' / 'dataset_catalog.csv'
COLUMNS = ['dataset_id', 'subject_id', 'date', 'item_id', 'kind', 'location', 'format', 'version',
           'producer_department', 'qc_status', 'eligibility', 'decided_on', 'source', 'note']
QC_STATUS = {'not_checked', 'needs_review', 'passed', 'failed', 'example'}
ELIGIBILITY = {'undecided', 'included', 'excluded'}


def load_catalog(path=CATALOG):
    with open(path, encoding='utf-8', newline='') as handle:
        reader = csv.DictReader(handle)
        if reader.fieldnames != COLUMNS:
            raise ValueError(f'자료 목록 열이 계약과 다릅니다: {reader.fieldnames}')
        return list(reader)


def find_datasets(path=CATALOG, include_examples=False, **match):
    """열=값으로 고른다. 같은 dataset 계열에서 판이 여럿이면 모두 돌려주므로 version을 보고 고른다."""
    rows = load_catalog(path)
    if not include_examples:
        rows = [r for r in rows if r['qc_status'] != 'example']
    return [r for r in rows if all(r.get(k) == v for k, v in match.items())]

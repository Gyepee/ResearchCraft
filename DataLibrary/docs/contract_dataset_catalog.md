# 계약: 자료 목록 dataset_catalog.csv

데이터 라이브러리의 자료 한 건 = 한 줄. 생산자는 자료를 만들거나 등록하는 연구동, 소비자는 자료를 읽는 모든 연구동과 `scripts/check_dataset_catalog.py`다. 분석에 쓸 자료를 고르는 근거는 이 목록 하나다.

## 열

| 열 | 뜻 | 예 |
|---|---|---|
| `dataset_id` | 자료 한 건의 고정 이름. 바꾸지 않는다 | `S01_2026-03-02_run1_v1` |
| `subject_id` | 대상(카드 신원과 같은 값) | `S01` |
| `date` | `YYYY-MM-DD` | `2026-03-02` |
| `item_id` | 대상 안의 항목(세션·측정·실행) | `run1` |
| `kind` | 자료 종류(소문자·밑줄) | `raw_recording`, `cleaned_table` |
| `location` | 자료 위치. 형식은 README 「자료 방식별 짓기」 | `<자료 루트>/S01/2026-03-02/run1.h5` |
| `format` | 파일 형식이나 DB 종류 | `hdf5`, `csv`, `sqlite`, `postgresql` |
| `version` | 판(정수). 다시 만들면 새 줄에 올린다 | `1` |
| `producer_department` | 만든·등록한 연구동 폴더 이름 | `DataLibrary` |
| `qc_status` | 품질 확인 상태 | 아래 |
| `eligibility` | 분석 적격 상태 | 아래 |
| `decided_on` | `qc_status`·`eligibility`를 정한 날 | `2026-03-04` |
| `source` | 근거(원시 자료·생성 코드·판단 키) | `card:DataLibrary/outputs/dashboard_cards/...` |
| `note` | 사람이 읽을 메모. 알려진 문제·벗어난 점 | |

## 상태 값

- `qc_status`: `not_checked`(아직 안 봄) · `needs_review`(사람이 봐야 함) · `passed` · `failed`
- `eligibility`: `undecided` · `included` · `excluded`(이유를 `note`에)
- 세 상태를 섞지 않는다: 목록에 있다(생성 완료) ≠ `passed`(품질 통과) ≠ `included`(분석 적격).
- `example`은 뼈대의 예시 행에만 쓴다. 실제 자료가 들어오면 예시 행을 지운다.

## 규칙

- 한 줄을 고치지 않고 판을 올린 새 줄을 더하는 것을 기본으로 한다. 상태 값만 바뀔 때는 같은 줄의 상태·`decided_on`·`source`를 고치고 그 근거(카드 판단 키)를 남긴다.
- 점검(`check_dataset_catalog.py`)은 열·ID 중복·상태 값·`needs_review` 행을 보고 카드로 올린다. 목록을 고치지 않는다.

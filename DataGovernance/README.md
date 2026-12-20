# DataGovernance

「데이터 거버넌스」 연구동. 모든 부처가 **자료를 찾고 읽는 공통 시작점**이고, 자료의 보존·쓰기 규칙과 이 연구단지의 대시보드(판단 기록·관측)를 맡는다. `campus.json`에서 `kind: dashboard`인 부처가 이 역할이다. (폴더 이름과 화면 이름은 연구자가 바꾼다.)

## 왜 이 부처를 두는가

- 맡는 질문 또는 일: 「그 자료는 어디 있고, 어떻게 읽으며, 누가 무엇을 써도 되나」와 「지금 사람이 봐야 할 것은 무엇이고 누가 처리 중인가」에 한곳에서 답한다. 이 부처가 없으면 부처마다 자료 경로와 읽는 법을 따로 적어 서로 어긋나고, 원본 자료를 누가 언제 고쳤는지, 어느 결과의 어느 판에 어떤 판단이 내려졌는지 남지 않는다.
- 다른 부처와 나누는 이유: 자료를 만드는 부처와 분석하는 부처가 각자 보존·쓰기 규칙을 정하면 결과에 맞춰 규칙이 움직인다. 규칙과 기록을 지키는 곳(여기)과 자료를 만들고 쓰는 곳(데이터 라이브러리·분석 부처)을 나눈다. 판단 기록도 결과를 만든 부처가 아니라 여기에 쌓는다.
- 끝나는 조건: 연구단지가 운영되는 동안 계속 둔다.

## 무엇이 필요할 때 어디를 여나

| 필요한 것 | 먼저 열 곳 |
|---|---|
| 자료 사용·보존·쓰기 권한 | [rules_data_governance.md](docs/rules_data_governance.md) |
| **이 자료를 분석하자**: 자료 찾기부터 읽기까지 | [guide_data_access.md](docs/guide_data_access.md#자료-분석을-시작할-때) |
| 자료가 어디에 어떤 형식으로 있나 | [guide_data_access.md](docs/guide_data_access.md#자료-위치) → 데이터 라이브러리의 [자료 목록](../DataLibrary/docs/dataset_catalog.csv) |
| 처음 보는 자료의 형식 | `python researchcraft/campus.py survey-data <경로> --output DataGovernance/docs/facts_<자료>_format.md` (읽기만) |
| 자료 위치가 바뀐 기록 | [log_data_moves.md](docs/log_data_moves.md) |
| 대시보드 운영(포트·관측·카드 생산기) | [guide_campus_operations.md](docs/guide_campus_operations.md) |
| 용어·연구 목적·실험 방법 | 중앙 부처 [연구 방향](../Central/docs/guide_research_direction.md)과 [메인 온톨로지](../Central/docs/ontology_terms.csv) |

공통 설정의 원본은 이 부처 `docs/`에 둔다. 비밀값(비밀번호·토큰)은 Git 밖 `*.local.json`이나 환경 변수에 둔다(`.gitignore`). 온톨로지·프로토콜의 원본은 중앙 부처, 자료 자체와 자료 목록은 데이터 라이브러리에 둔다.

## 입출력

| 항목 | 내용 |
|---|---|
| 입력 | 모든 부처의 `outputs/dashboard_cards/`, 부처 폴더의 파일 목록(경로·크기·수정 시각만), 자료 형식 검토 결과 |
| 출력 | 자료 규칙과 접근 안내(`docs/`), `outputs/review_records/`(판단·처리 기록, 추가만), `outputs/observations/`(관측 추이·문서 변경), `outputs/dashboard_cards/naming_check/`(규약 점검 카드) |
| 실행 진입점 | `python researchcraft/campus.py serve` · `observe` · `check` — 엔진 명령을 그대로 쓴다 |
| 정기 관측 | `DataGovernance/scripts/run_scheduled_observation.sh` (cron 등록은 승인 뒤, 등록하면 아래에 적는다) |
| 받은 인계 | [docs/log_handoffs.md](docs/log_handoffs.md) |

## 등록된 예약 작업

(없음. 등록하면 날짜·승인자·crontab 줄·로그 경로를 적는다.)

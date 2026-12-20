# DataLibrary

「데이터 라이브러리」 연구동. 여러 부처가 함께 읽는 자료와 그 **한 줄 목록**을 둔다. 자료를 어떤 방식(파일·DB·클라우드)으로 둘지는 연구자의 자료 방식에 맞춰 짓는다. 자료 규칙과 접근 안내는 [데이터 거버넌스](../DataGovernance/README.md), 연구 목적과 실험 방법은 [중앙 부처](../Central/README.md)에 있다. (폴더 이름과 화면 이름은 연구자가 바꾼다.)

자료 자체는 Git에 넣지 않는다. Git에는 이 안내, 자료 목록, 형식 계약, 목록을 읽는 코드만 있다.

## 왜 이 부처를 두는가

- 맡는 질문 또는 일: 여러 분석 부처가 함께 읽는 자료(정리된 자료와 그 판)를 한곳에 두고, 자료마다 위치·형식·품질·분석 적격 상태를 한 줄 목록으로 관리한다. 이 연구동이 없으면 부처마다 같은 자료를 따로 복사하고, 어느 판·어느 품질 상태의 자료로 분석했는지 알 수 없게 된다.
- 다른 부처와 나누는 이유: 자료 규칙을 정하는 곳(데이터 거버넌스)과 자료를 만들고 보관하는 곳(여기)을 나눈다. 분석 부처는 여기 자료를 읽기만 하고 결과는 자기 부처에 둔다. 자료의 저장 방식(파일·DB·클라우드)은 연구마다 다르므로, 그 방식에 맞춘 짓기를 이 연구동 하나에 모은다.
- 끝나는 조건: 연구단지가 운영되는 동안 계속 둔다. 연구가 끝나면 마지막 자료 목록과 보존 위치를 남기고 닫는다.

## 입출력

| 항목 | 내용 |
|---|---|
| 입력 | 원시 자료(위치는 [자료 접근 안내](../DataGovernance/docs/guide_data_access.md#자료-위치)), 자료를 만드는 부처의 산출물 |
| 출력 | [자료 목록](docs/dataset_catalog.csv)(한 자료 = 한 줄), 정리된 자료(아래 「자료 방식별 짓기」에서 정한 곳) |
| 형식 계약 | [contract_dataset_catalog.md](docs/contract_dataset_catalog.md) — 목록의 열과 상태 값 |
| 실행 진입점 | `python DataLibrary/scripts/check_dataset_catalog.py` — 목록을 점검하고 확인이 필요한 자료를 검토 카드로 올린다 |
| 목록 읽기 코드 | `DataLibrary/src/dataset_catalog.py` — 다른 부처는 이것으로 자료를 찾는다 |
| 검토 카드 | `dataset_catalog`(`campus.json`의 `card_producers`에 등록됨) |
| 정할 것 | [questions_data_library_setup.md](docs/questions_data_library_setup.md) — 연구자의 자료 방식을 묻는 질문 |
| 부처 전용 용어 | (필요해지면 `docs/ontology_terms_local.csv`) |
| 받은 인계 | [docs/log_handoffs.md](docs/log_handoffs.md) |

## 자료 방식별 짓기

연구자에게 [정할 것](docs/questions_data_library_setup.md)을 먼저 묻고, 답에 맞는 줄 하나를 고른다. 섞어 써도 된다(예: 원시는 서버 DB, 정리된 자료는 파일). 고른 방식과 날짜를 「이 연구단지의 자료 방식」에 적는다.

| 자료 방식 | 자료가 놓이는 곳 | 목록의 `location` | `src/`에 두는 것 |
|---|---|---|---|
| 파일(폴더 + CSV·HDF5·NWB·이미지 등) | 연구단지 밖 자료 폴더, 또는 `DataLibrary/outputs/<자료 종류>/<대상>_<날짜>/`(Git 밖) | 상대 경로 또는 `<자료 루트>/…`(루트는 `*.local.json`) | 형식별 읽기 함수 |
| 단일 DB 파일(SQLite 등) | 연구단지 밖 또는 `outputs/` 아래 `.sqlite` | `<파일>#<표>?<조건>` | 읽기 전용 연결(`mode=ro`) 함수 |
| 서버 DB(PostgreSQL·MySQL·DataJoint 등) | 그 서버 | `<스키마>.<표>?<기본키>` | 접속 설정을 `*.local.json`·환경 변수에서 읽는 조회 함수. 비밀번호는 Git에 넣지 않는다 |
| 클라우드·공유 저장소 | 그 저장소 | URL 또는 버킷 경로 | 내려받기·캐시 함수(캐시는 `outputs/`) |

어느 방식이든 지킬 것: 자료마다 목록에 한 줄, 새로 만든 자료는 새 판(`version`)으로, 생성 완료·품질·분석 적격은 따로 적는다([자료 규칙](../DataGovernance/docs/rules_data_governance.md)).

## 이 연구단지의 자료 방식

(연구자와 정하면 적는다. 예: 「2026-01-05 · 원시는 실험실 DB 서버, 정리된 자료는 /data/library 아래 HDF5, 목록은 dataset_catalog.csv」)

## 모듈

부처 안 일이 여러 갈래면 네 폴더에 같은 이름의 모듈을 둔다([모듈 나누기](../researchcraft/docs/guide_new_department.md#부처-안에서-모듈-나누기)). 모듈을 더할 때마다 한 줄씩 적는다.

| 모듈 | 맡는 일 | 더한 날 · 연구자 확인 |
|---|---|---|
| (아직 없음) | | |

연구 목적·가설·프로토콜은 [중앙 부처](../Central/README.md)가 정한다. 이 부처는 맡은 방법을 실행하고 결과와 한계를 기록한다.

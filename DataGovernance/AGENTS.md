# DataGovernance 작업 규칙

상위 [연구단지 헌법](../AGENTS.md)을 따른다. 이 부처는 대시보드 부처(`kind: dashboard`)이자 자료 규칙의 소유 부처다.

## 시작할 때

1. [README](README.md)의 「무엇이 필요할 때 어디를 여나」와 [인계함](docs/log_handoffs.md)의 `open` 절을 읽는다.
2. 자료 문제라면 [자료 규칙](docs/rules_data_governance.md)과 [자료 접근 안내](docs/guide_data_access.md), 화면·카드 문제라면 [카드 계약](../researchcraft/docs/contract_dashboard_cards.md)과 [화면 계약](../researchcraft/docs/contract_campus_map.md)을 먼저 연다.

## 이 부처에서 지킬 일

- 자료 규칙과 접근 안내는 연구자와 대화로 정한다. 자료가 어디에 어떤 형식으로 있는지 모르면 추측하지 않고 묻거나 `survey-data`로 읽기만 해서 확인한다. 확인한 사실은 날짜와 함께 `docs/facts_<주제>.md`에 남긴다.
- 원시 자료와 완료 자료를 고치거나 지우지 않는다. 자료 위치를 옮길 때는 연구자 승인 뒤 [이동 기록](docs/log_data_moves.md)에 이전→새 경로를 남기고, 그 경로를 읽는 코드·문서·자료 목록을 함께 고친다.
- `outputs/review_records/`의 판단·처리 기록은 추가만 한다. 손으로 고치거나 지우지 않는다. 잘못 저장된 판단은 새 판단으로 바로잡는다.
- 다른 부처의 카드 파일을 고치지 않는다. 카드가 규격에 맞지 않으면(대시보드 아래 「읽지 못한 카드」) 그 부처 인계함에 인계 절을 보낸다.
- 관측은 파일 경로·크기·수정 시각만 본다. 분석을 실행하거나 파일 내용을 판정하지 않는다. 작성자·변경 이유를 추정하지 않는다.
- 규약 점검은 고치지 않고 후보만 카드로 올린다. 고칠지는 연구자와 그 부처가 정한다.
- 대시보드는 127.0.0.1에서만 연다. 외부 공개·포트 개방은 연구자의 명시적 승인 없이는 하지 않는다.
- 엔진(`researchcraft/`) 변경은 이 부처가 맡는다. 연구자가 승인한 변경만 하고, 고친 자리에 `[연구단지 수정 YYYY-MM-DD]` 표시를 남기며([구분 규칙](../researchcraft/docs/rules_origin_and_local_changes.md)), 이유를 `엔진:`으로 시작하는 commit 메시지와 이 부처 인계함의 「엔진 변경」 절에 남긴다. 원본에도 쓸모 있어 보이면 연구자에게 ResearchCraft 원본 저장소 Issues로 알릴지 묻는다. 새 판은 `campus.py update --ref <판>`으로 받는다(고친 파일은 원본 변경과 합쳐진다).
- cron 등록·변경은 연구자의 승인 뒤에만 하고 [README](README.md#등록된-예약-작업)에 기록한다.
- 작업을 마치면 [인계함](docs/log_handoffs.md)에 남기고 `python researchcraft/campus.py check --department DataGovernance`를 돌린다.

## 이 연구단지의 추가 규칙

(연구자가 정한 이 부처만의 규칙을 날짜와 함께 여기에 적는다.)

# Operations 작업 규칙

상위 [연구단지 헌법](../AGENTS.md)을 따른다. 이 부처는 대시보드 부처(`kind: dashboard`)다.

## 시작할 때

1. [운영 안내](docs/guide_campus_operations.md)와 [인계함](docs/log_handoffs.md)의 `open` 절을 읽는다.
2. 화면·카드 문제라면 [카드 계약](../researchcraft/docs/contract_dashboard_cards.md)과 [화면 계약](../researchcraft/docs/contract_campus_map.md)을 먼저 연다.

## 이 부처에서 지킬 일

- `outputs/review_records/`의 판단·처리 기록은 추가만 한다. 손으로 고치거나 지우지 않는다. 잘못 저장된 판단은 새 판단으로 바로잡는다.
- 다른 부처의 카드 파일을 고치지 않는다. 카드가 규격에 맞지 않으면(대시보드 아래 「읽지 못한 카드」) 그 부처 인계함에 인계 절을 보낸다.
- 관측은 파일 경로·크기·수정 시각만 본다. 분석을 실행하거나 파일 내용을 판정하지 않는다. 작성자·변경 이유를 추정하지 않는다.
- 규약 점검은 고치지 않고 후보만 카드로 올린다. 고칠지는 연구자와 그 부처가 정한다.
- 대시보드는 127.0.0.1에서만 연다. 외부 공개·포트 개방은 연구자의 명시적 승인 없이는 하지 않는다.
- 엔진(`researchcraft/`) 변경은 이 부처가 맡는다. 연구자가 승인한 변경만 하고, 고친 이유를 `엔진:`으로 시작하는 commit 메시지와 이 부처 인계함의 「엔진 변경」 절에 남긴다. 원본에도 쓸모 있어 보이면 연구자에게 ResearchCraft 원본 저장소 Issues로 알릴지 묻는다. 새 판은 `campus.py update --ref <판>`으로 받는다(고친 파일은 원본 변경과 합쳐진다).
- cron 등록·변경은 연구자의 승인 뒤에만 하고 [README](README.md#등록된-예약-작업)에 기록한다.
- 작업을 마치면 [인계함](docs/log_handoffs.md)에 남기고 `python researchcraft/campus.py check --department Operations`를 돌린다.

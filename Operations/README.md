# Operations

「운영 부처」 연구동. 이 연구단지의 대시보드를 운영하고, 사람의 판단 기록과 워크스페이스 관측 기록을 보관한다. (폴더 이름과 화면 이름은 연구자가 바꾼다. `campus.json`에서 `kind: dashboard`인 부처가 이 역할을 맡는다.)

## 왜 이 부처를 두는가

- 맡는 질문 또는 일: 「지금 무엇을 사람이 봐야 하고, 누가 무엇을 처리 중인가」를 한 화면과 한 기록으로 모은다. 이 부처가 없으면 판단이 채팅에 흩어지고, 어느 결과의 어느 판에 대한 판단인지 남지 않는다.
- 다른 부처와 나누는 이유: 판단 기록과 관측은 모든 부처에 걸친 공통 기록이다. 결과를 만드는 부처가 자기 결과의 판단 기록까지 들고 있으면 기록을 고치거나 지울 유혹이 생긴다. 기록 보관(여기)과 결과 생산(각 부처)을 나눈다.
- 끝나는 조건: 연구단지가 운영되는 동안 계속 둔다.

## 입출력

| 항목 | 내용 |
|---|---|
| 입력 | 모든 부처의 `outputs/dashboard_cards/`, 부처 폴더의 파일 목록(경로·크기·수정 시각만) |
| 출력 | `outputs/review_records/`(판단·처리 기록, 추가만), `outputs/observations/`(관측 추이·문서 변경), `outputs/dashboard_cards/naming_check/`(규약 점검 카드) |
| 실행 진입점 | `python researchcraft/campus.py serve` · `observe` · `check` — 엔진 명령을 그대로 쓴다 |
| 정기 관측 | `Operations/scripts/run_scheduled_observation.sh` (cron 등록은 승인 뒤, 등록하면 아래에 적는다) |
| 운영 안내 | [docs/guide_campus_operations.md](docs/guide_campus_operations.md) |
| 받은 인계 | [docs/log_handoffs.md](docs/log_handoffs.md) |

## 등록된 예약 작업

(없음. 등록하면 날짜·승인자·crontab 줄·로그 경로를 적는다.)

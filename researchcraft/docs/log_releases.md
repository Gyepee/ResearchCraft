# 기록: ResearchCraft 판별 변경

새 판은 위에 추가한다. 형식: 판 · 날짜 · 바뀐 점 · 빌려 간 쪽이 할 일 · 호환.

## v0.1.0-beta.2 · 2026-12-20

GitHub에서 받아 건설·업데이트까지 실제로 해 보며 찾은 문제를 고쳤다.

- 건설: `build`가 지은 그대로를 첫 commit으로 남긴다(로컬, Git 사용자 이메일이 설정돼 있을 때). 전에는 commit이 없어 `update`가 엔진 파일 전체를 「commit하지 않은 변경」으로 보고 멈췄다.
- 건설: `campus.json`의 `built`에 호스트 고유 경로(`path`)를 더 이상 기록하지 않는다(헌법: 호스트 고유 경로는 Git에 넣지 않는다).
- 업데이트: commit이 하나도 없으면 무엇을 해야 하는지 알려 주고 멈춘다. 실패는 파이썬 오류 출력 대신 한 줄 안내로 끝난다.
- 만든 사람 표기: 루트 `NOTICE`·`CITATION.cff`를 더하고 README에 만든 사람(Jisoo Jung)을 적었다. 둘 다 엔진 파일이라 `update`로 함께 받는다.
- 문서: 엔진 경로 목록에 `.vscode/`·`NOTICE`·`CITATION.cff`를 맞췄다. README의 판 번호는 `researchcraft/VERSION`을 가리키게 했다.
- 빌려 간 쪽이 할 일: 이미 지었는데 commit이 없다면 `git add -A && git commit -m "연구단지 건설"`을 한 뒤 `update --ref v0.1.0-beta.2`. `campus.json`의 `built.path`는 지워도 된다.
- 호환: 카드·판단 기록 형식은 그대로다.

## v0.1.0-beta.1 · 2026-12-20

첫 베타 배포판(한국어판). 실험실 연구단지(2026-12-20 화면)의 대시보드 규격을 연구 주제와 무관하게 일반화했다.

- 엔진: 등록부 `campus.json`, 카드 `campus_card/1`(신원 `subject_id`·`item_id`·`date`·`condition`), 판에 묶인 판단·처리 기록(추가만), 관측 추이·문서 변경, 규약 점검 카드, 새 부처 만들기, 엔진 업데이트 명령.
- 시험: Python 3.8·3.9·3.10·3.11·3.12·3.13에서 `selftest`·`check` 통과.
- 화면: 실험실 원본 CSS 세 개·픽셀 그림·글꼴을 그대로 사용. 카드 배치 `layoutCard`와 선택 막대 `selectionBar`는 실험실 동작을 옮김. 새로 더한 것: 기간별 검토 표(일·주·월), 기간 단추와 날짜 지정, 「처리 끝」 목록, 엔진 판 배지.
- 설계도와 건설: 받아 온 폴더는 설계도(`status: blueprint`)이며 대시보드가 바로 열리고 「에이전트와 함께 연구단지 건설을 시작하세요」를 안내한다. `build --path`로 연구자가 정한 경로에 전체를 옮겨 짓는다.
- 연구동 신설: 에이전트가 역할·목적을 질문 형식으로 묻는 절차와 부처 안 모듈 나누기(`guide_new_department.md`). `new-department --purpose --split-reason --done-when`으로 연구자의 답을 README에 바로 적는다.
- 근거 변경 감지: 카드에 근거 파일의 판을 기록하고, 카드를 쓴 뒤 근거가 바뀌면 「현재 근거 확인 대기」로 판단 저장을 막는다.
- 자료 검토: `survey-data`(폴더·CSV·JSON·SQLite 구조를 읽기만 해서 요약)와 카드 설계서 양식. 새 카드 도구는 연구자가 설계서를 확인한 뒤 만든다.
- 기준 이미지: 가상 예시 자료로 찍은 카드 두 장, 연구단지 전체, 연구동 상태별 네 장.
- 규약: 구조·이름·협업과 인계·온톨로지·카드 계약·화면 계약·빌려주기.
- 예시 부처: `Central`(중앙), `Operations`(대시보드), `EmptyModule`(빈 모듈).
- 빌려 간 쪽이 할 일: 처음 받음.
- 호환: 실험실 `dashboard_card/1` 카드는 그대로 읽지 않는다(`animal_id`→`subject_id`, `scan_id`→`item_id`로 바꾸는 생산기 필요).

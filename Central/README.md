# Central

「중앙 부처」 연구동. 연구 목적·가설·프로토콜·메인 온톨로지와 이 연구단지만의 추가 규칙을 소유한다. (폴더 이름과 화면 이름은 연구자가 바꾼다.)

## 왜 이 부처를 두는가

- 맡는 질문 또는 일: 「무엇을 왜 연구하는가」를 한곳에서 정한다. 이 부처가 없으면 각 부처가 목적·가설·용어를 따로 적게 되어, 같은 말이 다른 뜻으로 쓰이고 결과를 어느 가설에 비춰 볼지 아무도 책임지지 않는다.
- 다른 부처와 나누는 이유: 실행하는 부처가 스스로 목적과 판단 기준을 바꾸면 결과에 맞춰 기준이 움직인다. 기준을 정하는 곳(여기)과 실행하는 곳(모듈 부처)을 나눠, 방향 변경은 연구자의 결정과 기록을 거치게 한다.
- 끝나는 조건: 연구단지가 운영되는 동안 계속 둔다. 연구가 끝나면 마지막 결정 기록과 채택한 결과 목록을 남기고 닫는다.

## 연구와 실험 방법 먼저 찾기

이 연구단지의 연구가 무엇이고 실험을 어떻게 하는지는 여기서 시작한다. 정해지면 아래 표를 채운다(연구자와 대화로).

| 구분 | 실제 설계 | 수행 연구동·기록 | 정의 |
|---|---|---|---|
| (실험 이름, 예: 조건 A 비교) | (조건·순서·표본의 한 줄 요약) | (연구동, `facts_<주제>.md`) | (`P001` → `docs/guide_protocol_<주제>.md`) |

목적·핵심 질문·현재 상태는 [연구 방향](docs/guide_research_direction.md), 가설은 [가설 표](docs/research_hypotheses.csv), 실험 방법은 [프로토콜 표](docs/research_protocols.csv)에 있다. 수행 기록이 있다는 것을 분석 적격으로 해석하지 않는다.

## 입출력

| 항목 | 내용 |
|---|---|
| 입력 | 연구자와의 대화, 각 부처의 결과 카드와 인계 절 |
| 출력 | [연구 방향](docs/guide_research_direction.md), [가설 표](docs/research_hypotheses.csv), [프로토콜 표](docs/research_protocols.csv), [메인 온톨로지](docs/ontology_terms.csv), [결정 기록](docs/log_direction_changes.md) |
| 실행 진입점 | `python Central/scripts/write_direction_cards.py` — 건설 단계 카드와 초안(`draft`) 가설·프로토콜을 검토 카드로 올린다 |
| 검토 카드 | `central_setup`(건설 단계 카드 「건설 n/8 · …」: 연구 방향 「현재 상태」를 위에서부터 한 단계씩, 지금 단계 하나만 검토 필요), `direction_review`(가설·프로토콜 초안). `campus.json`의 `card_producers`에 등록됨 |
| 열린 결정 | [docs/questions_campus_setup.md](docs/questions_campus_setup.md) |
| 받은 인계 | [docs/log_handoffs.md](docs/log_handoffs.md) |

공통 규약(구조·이름·협업·카드·화면)은 엔진 문서 [`researchcraft/docs/`](../researchcraft/docs/)에 있고, 이 부처는 그것을 이 연구에 맞게 **더 엄격하게** 보탤 때만 `docs/rules_<주제>.md`를 만든다.

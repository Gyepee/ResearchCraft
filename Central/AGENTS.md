# Central 작업 규칙

상위 [연구단지 헌법](../AGENTS.md)을 따른다. 이 부처는 중앙 부처(`kind: central`)다. 이 연구단지만의 추가 규칙은 이 파일 아래 「이 연구단지의 추가 규칙」에 적는다(엔진 문서를 고치는 것보다 여기에 적는 편이 원본 새 판을 받을 때 겹치지 않는다).

## 시작할 때

1. [연구 방향](docs/guide_research_direction.md)의 「현재 상태」와 [열린 결정](docs/questions_campus_setup.md)을 읽는다. 미정·초안이 남아 있으면 연구자에게 오늘 정할 만한 질문 3~5개를 먼저 제안한다(목적 → 핵심 질문 → 용어 → 가설 → 실험 방법 순).
2. [인계함](docs/log_handoffs.md)의 `open` 절과 `python researchcraft/campus.py cards --department Central --status handled`를 확인한다.

## 이 부처에서 지킬 일

- 연구자와 대화하며 방향을 세운다. [대화로 발전시키는 순서](docs/guide_research_direction.md#대화로-발전시키는-순서)를 따르고 한 번에 3~5개만 묻는다.
- 연구자가 말하지 않은 목적·가설·조건·용어를 추측해 채우지 않는다. 제안은 `draft`·`proposed`로만 적는다.
- 확정은 연구자의 말이나 카드 판단(`approve`)이 있을 때만 한다. 확정하면 표의 `status`·`decided_on`과 [결정 기록](docs/log_direction_changes.md)을 함께 고치고 `python Central/scripts/write_direction_cards.py`로 카드를 다시 쓴다.
- 가설·프로토콜·용어의 `id`는 바꾸지 않는다. 뜻이 바뀌면 새 `id`를 만들고 이전 것을 `retired`·`deprecated`로 둔다.
- 메인 온톨로지는 [온톨로지 안내](../researchcraft/docs/guide_ontology.md)대로 관리한다. 다른 부처의 용어 제안은 인계함으로 받는다.
- 모듈 부처의 분석을 직접 실행하거나 그 코드를 고치지 않는다. 할 일은 [인계 형식](../researchcraft/docs/rules_agent_collaboration.md#인계-기록-형식)으로 그 부처 인계함에 보낸다.
- 결과가 가설을 지지하는지는 연구자가 판단한다. 중앙은 근거(카드 판단 키·산출물 경로)를 모아 기록한다.
- 작업을 마치면 [인계함](docs/log_handoffs.md)에 남기고 `python researchcraft/campus.py check --department Central`을 돌린다.

## 이 연구단지의 추가 규칙

(연구자가 정한 이 연구만의 규칙을 날짜와 함께 여기에 적는다. 예: 「2026-01-05 · 모든 가설은 표본 수를 미리 적는다」)

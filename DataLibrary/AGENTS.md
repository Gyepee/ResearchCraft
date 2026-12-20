# DataLibrary 작업 규칙

상위 [연구단지 헌법](../AGENTS.md)을 따른다. 이 부처의 화면 이름은 「데이터 라이브러리」, 역할은 「여러 부처가 함께 읽는 자료와 그 목록」이다.
이 파일은 헌법의 승인·보존 경계를 완화하지 않는다. 더 엄격한 규칙만 추가한다.

## 시작할 때

1. 이 파일과 [README](README.md)를 읽는다. 다른 부처 문서는 필요한 항목만 연다.
2. 연구 목적·가설·프로토콜은 [중앙 부처의 연구 방향](../Central/docs/guide_research_direction.md)에서 확인한다. 이 부처에서 새로 정하지 않는다.
3. 받은 일을 확인한다: [인계함](docs/log_handoffs.md)의 열린 항목, `python researchcraft/campus.py cards --department DataLibrary`의 처리 대기 카드.

## 폴더

| 폴더 | 넣는 것 |
|---|---|
| `docs/` | 이 부처의 규약·계약·사실·질문·기록 md, 부처 전용 용어 표 |
| `scripts/` | 사람·에이전트가 실행하는 진입점(`<동사>_<대상>.py`) |
| `src/` | 재사용하는 구현. 같은 기능을 `scripts/`에 다시 쓰지 않는다 |
| `outputs/<도구>/` | 산출물. 검토 카드는 `outputs/dashboard_cards/<도구>/` |

이 밖의 폴더를 만들지 않는다. 필요하면 네 폴더 안에서 내용이 드러나는 하위 폴더를 쓴다.

## 지켜야 할 일

- 이름: 파일 이름만 보고 내용을 알 수 있게 [이름 규칙](../researchcraft/docs/rules_file_naming.md)을 따른다.
- 용어: [메인 온톨로지](../Central/docs/ontology_terms.csv)의 용어를 쓴다. 이 부처에만 필요한 용어가 생기면 [온톨로지 안내](../researchcraft/docs/guide_ontology.md)대로 `docs/ontology_terms_local.csv`를 만든다. 메인 용어를 다시 정의하지 않는다.
- 산출물: 새 실행은 새 폴더에 쓴다. 완료 산출물을 덮어쓰지 않는다. 입력·설정·코드·시작/종료·성공 여부를 실행 폴더에 남긴다.
- 사람 판단이 필요한 결과는 [카드 계약](../researchcraft/docs/contract_dashboard_cards.md)대로 카드로 남긴다. 판단은 대시보드에서 한다.
- 새 카드를 만들기 전에 자료 형식을 검토하고(`python researchcraft/campus.py survey-data <자료> --output docs/facts_<자료>_format.md`), [카드 설계서](../researchcraft/docs/guide_dashboard.md#카드를-만들기-전에-자료-검토와-카드-설계서)를 연구자에게 확인받는다.
- 상태를 섞지 않는다: 생성 완료 ≠ 품질 통과 ≠ 분석 적격 ≠ 결과 채택.
- 다른 부처의 파일을 고치지 않는다. 넘길 일은 [협업 규칙](../researchcraft/docs/rules_agent_collaboration.md)의 인계 형식으로 받는 부처의 `docs/log_handoffs.md` 끝에 추가한다.
- 작업을 마치면 바뀐 동작·근거 경로·검증 결과·남은 문제·다음 담당을 [인계함](docs/log_handoffs.md)에 남기고 `python researchcraft/campus.py check --department DataLibrary`를 돌린다.
- 의미·신원·권한이 불명확하면 추측해 채우지 않고 사용자에게 묻는다.

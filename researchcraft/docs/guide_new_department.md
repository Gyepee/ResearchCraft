# 안내: 연구동(부처) 신설과 부처 안 모듈 나누기

ResearchCraft 엔진 안내. 연구자가 「이런 연구동이 필요해」라고 말하면 에이전트는 이 문서대로 한다. 연구동은 대시보드의 건물이고, 실제로는 부처 폴더 하나다.

## 원칙

- **연구동의 역할과 목적은 연구자가 정한다.** 에이전트는 질문하고, 답을 그대로 옮기고, 초안을 보여 주고 확인받는다. 답하지 않은 칸을 추측해 채우지 않는다.
- 한 번에 3~5개만 묻는다. 앞의 답에 따라 다음 질문을 고른다.
- 이미 있는 부처로 충분할 수 있다. 새로 만들기 전에 「기존 부처에 넣으면 안 되는 이유」를 함께 묻는다.
- 연구자가 「일단 만들고 나중에 정하자」고 하면 만들 수 있다. 그때 README의 빈 칸은 비워 두고(점검 카드가 주의로 알린다), 정할 질문을 그 부처 `docs/questions_department_setup.md`에 남긴다.

## 1단계: 묻기 (질문 형식)

아래 순서로 묻는다. 괄호 안은 답이 들어갈 곳이다.

**첫 묶음: 왜 필요한가**

1. 「이 연구동이 맡을 질문이나 일은 무엇인가요? 이 연구동이 없으면 무엇을 못 하게 되나요?」 (README 「맡는 질문 또는 일」, `--purpose`)
2. 「기존 연구동(〈부처 목록〉)에 넣지 않고 따로 두려는 이유는 무엇인가요? 방법·자료·책임·실행 환경 중 무엇이 다른가요?」 (「다른 부처와 나누는 이유」, `--split-reason`)
3. 「이 연구동의 일이 끝났다고 볼 기준은 무엇인가요? 계속 운영하는 연구동인가요?」 (「끝나는 조건」, `--done-when`)

**둘째 묶음: 이름과 연결**

4. 「대시보드에 보일 이름은 무엇으로 할까요? 폴더 이름은 영문으로 〈제안〉이 어떨까요?」 (`--label`, 폴더 이름)
5. 「한 줄로 역할을 쓴다면?」 (`--role`)
6. 「이 연구동은 어느 연구동에서 무엇을 받고, 결과를 어디로 넘기나요? 아직 모르면 나중에 정해도 됩니다.」 (`campus.json` `relations`, README 「입출력」)
7. 「중앙 부처의 어느 가설·프로토콜과 관련 있나요?」 (중앙 부처 `research_hypotheses.csv`의 `departments`)

**셋째 묶음: 사람이 볼 것** (자료가 있을 때. 없으면 나중에)

8. 「결과 중 사람이 직접 보고 판단해야 하는 것은 무엇인가요? 어떤 값이 나오면 검토가 필요한가요?」 (카드 설계서)
9. 「자료는 어디에 있고 어떤 형식인가요? 모르면 제가 읽기만 해서 형식을 먼저 정리해 드릴게요.」 (`campus.py survey-data`)

질문 예(대화에 그대로 쓸 수 있는 형식):

```
새 연구동을 만들기 전에 세 가지만 여쭤볼게요.
1. 이 연구동이 맡을 질문이나 일은 무엇인가요? (예: 「원시 신호에서 사건을 검출한다」)
2. 지금 있는 Central·Operations·EmptyModule에 넣지 않고 따로 두려는 이유는요?
3. 이 일이 끝났다고 볼 기준이 있나요, 아니면 계속 운영하나요?
```

## 2단계: 초안 보여 주기

답을 받으면 만들기 전에 초안을 보여 주고 확인받는다.

```
이렇게 만들까요?
- 폴더: SignalAnalysis · 화면 이름: 신호 분석 · 역할: 원시 신호의 잡음 제거와 사건 검출
- 왜 두는가: 맡는 일 … / 나누는 이유 … / 끝나는 조건 …
- 관계: Central → SignalAnalysis (실험 계획, 참조) — 나중에 정해도 됨
```

## 3단계: 만들기

```bash
python researchcraft/campus.py new-department SignalAnalysis \
  --label "신호 분석" --role "원시 신호의 잡음 제거와 사건 검출" \
  --purpose "<연구자의 답 1>" --split-reason "<연구자의 답 2>" --done-when "<연구자의 답 3>"
```

- 네 폴더(`docs`·`scripts`·`src`·`outputs`)와 README·AGENTS·CLAUDE·인계함이 만들어지고, `campus.json`에 `kind: module`로 등록된다. 대시보드에 새 연구동이 다음 빈 칸에 나타난다.
- 관계가 정해졌으면 `campus.json`의 `relations`에 추가한다([구조 규칙](rules_campus_structure.md#관계연결선)).
- 중앙 부처 [결정 기록](../../Central/docs/log_direction_changes.md)(중앙 부처 폴더 이름에 맞춰)에 「연구동 신설」 한 줄을 남긴다.
- `python researchcraft/campus.py check --department SignalAnalysis`로 확인한다.

## 4단계: 일을 시작하기

1. 자료 형식 검토: `campus.py survey-data <자료> --output SignalAnalysis/docs/facts_<자료>_format.md`
2. 카드 설계서 `SignalAnalysis/docs/contract_<도구>_cards.md` 초안 → 연구자 확인([절차](guide_dashboard.md#카드를-만들기-전에-자료-검토와-카드-설계서))
3. `src/`에 구현, `scripts/`에 진입점, 카드 생산기 등록(`campus.json`의 `card_producers`)
4. 시험 카드 1~2장을 대시보드에서 연구자와 확인

## 부처 안에서 모듈 나누기

한 부처 안에서 일이 여러 갈래로 늘어나면, 새 최상위 폴더를 만들지 않고 **네 폴더 안에 같은 이름의 모듈**을 둔다. 한 모듈은 네 폴더에 같은 이름으로 흩어져 있다.

| 모듈 `event_detection`의 자리 | 넣는 것 |
|---|---|
| `src/event_detection/` | 구현(파이썬 패키지면 `__init__.py`) |
| `scripts/run_event_detection.py`, `scripts/write_event_detection_cards.py` | 실행 진입점·카드 생산기 |
| `outputs/event_detection/<대상>_<날짜>[_<조건>]/` | 실행 산출물 |
| `outputs/dashboard_cards/event_detection/` | 그 모듈의 카드(도구 이름 = 모듈 이름) |
| `docs/contract_event_detection.md`, `docs/contract_event_detection_cards.md` | 입출력 계약·카드 설계서 |

- 모듈 이름은 [이름 규칙](rules_file_naming.md)대로 소문자·밑줄, 다루는 대상과 기능이 드러나게.
- 새 모듈을 더할 때도 1단계의 첫 묶음(무엇을·왜 따로·언제 끝)을 짧게 묻고, 답을 부처 README 「입출력」 아래 「모듈」 표에 한 줄로 남긴다.
- 모듈이 다른 부처와 자료를 직접 주고받기 시작하거나, 책임자·실행 환경이 달라지면 독립 연구동으로 올릴지 연구자에게 묻는다. 올릴 때는 `new-department`로 새 부처를 만들고 모듈 폴더를 옮기며, 완료 산출물은 옮기지 않고 이전 경로를 인계함에 남긴다.

## 연구동을 닫거나 합칠 때

- 연구자에게 이유와 남길 것을 묻는다. 완료 산출물과 판단 기록은 지우지 않는다.
- `campus.json`에서 등록을 빼면 대시보드에서 사라진다. 폴더는 연구자가 정한 보관 위치로 옮기고, 결정 기록에 남긴다.

# 안내: 용어와 온톨로지를 대화로 정하기

> 원본: ResearchCraft (Jisoo Jung). 이 연구단지에서 고친 곳은 「연구단지 수정」 표시로 구분한다([구분 규칙](rules_origin_and_local_changes.md)).

ResearchCraft 엔진 규약. 자주 쓰는 말과 뜻이 겹치는 말을 연구자와의 대화로 정리해, 모든 부처가 같은 이름으로 같은 것을 가리키게 한다.

## 어디에 두나

| 표 | 위치 | 언제 |
|---|---|---|
| 메인 온톨로지 | `<중앙 부처>/docs/ontology_terms.csv` | 항상. 둘 이상의 부처가 쓰는 말, 화면·카드·문서에 나오는 말 |
| 부처 온톨로지 | `<부처>/docs/ontology_terms_local.csv` | 그 부처 안에서만 쓰는 말이 생겼을 때만. 미리 만들지 않는다 |

부처 온톨로지는 메인에 있는 `term_id`를 다시 정의할 수 없다. 메인 용어를 좁히거나 구체화할 때는 `extends`에 메인 `term_id`를 적는다. 다른 부처도 그 말을 쓰기 시작하면 중앙으로 올린다.

## 열

| 열 | 뜻 |
|---|---|
| `term_id` | 바꾸지 않는 식별자. 소문자·밑줄(예: `same_goal_day`). 코드·파일·카드에서 이 철자를 쓴다 |
| `label_ko` | 대화·문서에서 쓰는 한국어 이름 |
| `definition` | 한두 문장의 뜻. 무엇이 포함되고 무엇이 빠지는지 |
| `synonyms` | 같은 뜻으로 쓰이던 다른 말, `\|`로 구분. 앞으로는 `label_ko`를 쓴다 |
| `distinct_from` | 헷갈리는 다른 용어의 `term_id`, `\|`로 구분 |
| `scope` | `campus`(운영 용어) 또는 `research`(연구 용어) |
| `status` | `proposed` → `accepted` → `deprecated` |
| `decided_on` | 연구자가 정한 날짜 `YYYY-MM-DD`(제안 중이면 비움) |
| `source` | 근거: 대화 날짜, 문서·논문·프로토콜 경로 |
| `extends` | 부처 표에만 있음. 구체화한 메인 `term_id` |

## 대화로 정하는 절차

중앙 부처 에이전트가 진행한다. 다른 부처 에이전트는 후보만 중앙 인계함에 올린다.

1. **후보 모으기**: 대화·문서·카드에서 같은 것을 여러 이름으로 부르거나, 한 이름이 여러 뜻으로 쓰인 경우를 모은다. 출처를 함께 적는다.
2. **한 번에 3~5개씩 묻기**: 연구자에게 아래 형식으로 묻는다. 답을 추측해 채우지 않는다.
   ```
   「세션」과 「기록」이 같은 것을 가리키나요?
   - 지금 쓰이는 곳: Central/docs/guide_research_direction.md 12행(세션), SignalAnalysis/README.md(기록)
   - 제안: term_id `recording_session`, 이름 「기록 세션」, 뜻 「장비를 한 번 켜고 끌 때까지의 연속 기록」
   - 헷갈리는 말: `trial`(한 시행), `experiment_day`(하루)
   ```
3. **`proposed`로 적기**: 답을 받으면 표에 `proposed`로 넣고 `source`에 대화 날짜를 적는다.
4. **확정**: 연구자가 확인하면 `accepted`와 `decided_on`을 채운다. 결정 내용은 중앙 부처 `docs/log_direction_changes.md`에도 한 줄 남긴다.
5. **바꾸기**: 뜻이 바뀌면 같은 `term_id`의 정의를 고치지 않는다. 새 `term_id`를 만들고 이전 것을 `deprecated`로 두며 `distinct_from`으로 잇는다. 이미 완료된 산출물의 이름은 고치지 않는다.

## 쓰는 법

- 문서에서는 `label_ko`를 쓰고, 처음 나올 때나 모호할 때 `term_id`를 백틱으로 함께 적는다.
- 코드·파일·카드 필드에는 `term_id` 철자를 그대로 쓴다.
- 표에 없는 새 통제 용어를 코드에 먼저 쓰지 않는다. 제안부터 한다.
- 일반 단어(분석, 그림, 확인 등)는 온톨로지에 올리지 않는다. 철자를 고정해야 할 때만 올린다.

## 점검

`python researchcraft/campus.py check`가 확인한다: 열 순서, `term_id` 형식과 중복, `status` 값, 같은 말이 두 용어에 걸리는 경우(주의), 부처 표가 메인 용어를 다시 정의하는 경우(오류), `extends` 대상이 메인에 없는 경우(주의).

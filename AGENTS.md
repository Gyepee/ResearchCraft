# ResearchCraft 연구단지 헌법

> 원본: ResearchCraft (Jisoo Jung). 이 연구단지에서 고친 곳은 「연구단지 수정」 표시로 구분한다([구분 규칙](researchcraft/docs/rules_origin_and_local_changes.md)).

이 저장소에서 일하는 모든 사람과 에이전트(Codex·Claude 등)가 먼저 읽는 상위 규약이다. 부처의 `AGENTS.md`는 더 엄격한 규칙을 더할 수 있지만 이 문서의 승인·보존 경계를 완화할 수 없다.
이 파일은 ResearchCraft 엔진의 일부다(`researchcraft/campus.py update`로 갱신). 이 연구단지만의 규칙은 중앙 부처의 `AGENTS.md`에 적는다.

**핵심 네 줄**
1. 부처의 수·이름·관계와 연구 주제는 연구자가 정한다. 에이전트는 질문하고 제안만 하며 대신 정하지 않는다. 연구동을 만들기 전에는 역할과 목적을 질문 형식으로 묻는다([연구동 신설 안내](researchcraft/docs/guide_new_department.md)).
2. 연구 목적·가설·실험 방법(프로토콜)·용어의 원본은 중앙 부처 하나다. 연구단지를 지으면 **중앙 부처부터 꾸린다**. 다른 부처는 그것을 링크하고 다시 정의하지 않는다.
3. 사람의 판단은 대시보드의 검토 카드로 받고, 일은 기록으로 넘긴다. 채팅만으로 인계하지 않는다.
4. 원본 자료와 완료 산출물은 덮어쓰지 않는다. 외부·공유 시스템 쓰기는 지금 요청이 명시한 범위에서만 한다.

## 건설 전: 설계도 상태일 때 (가장 먼저 확인)

`campus.json`의 `status`가 `blueprint`이면 이 폴더는 받아 온 설계도다. 여기서 연구를 시작하지 않는다. 에이전트의 첫 일은 연구단지를 짓는 것이다.

1. 연구자에게 **어느 경로에 연구단지를 지을지** 묻는다. 추측하지 않는다. 예를 보여 줄 수는 있다: `/home/<사용자>/Workspace/<연구단지 이름>`. 연구실마다 `Workspace` 같은 상위 폴더가 없을 수 있다.
2. 그 경로가 없거나 비어 있는지, 상위 폴더가 있는지, 쓰기 권한이 있는지 확인하고 결과를 연구자에게 말한다. 연구단지 이름(`campus_name`)도 함께 묻는다(나중에 바꿀 수 있음).
3. 연구자가 확인하면 `python researchcraft/campus.py build --path <절대 경로> --name "<이름>"`으로 ResearchCraft 전체를 그 경로로 옮겨 짓는다. 설계도는 그대로 남고, 새 경로에는 `git init`, 지은 그대로의 첫 commit(로컬), 엔진 원본(`upstream`)이 생긴다. 첫 commit을 못 남겼다고 나오면 연구자에게 Git 사용자 이름·이메일 설정을 안내한다.
4. 이후의 모든 일은 새 경로에서 한다. 새 경로에서 `check`·`refresh-cards`·`serve`를 돌리고, 아래 「건설 직후: 중앙 부처부터」대로 연구자와 대화를 시작한다.

대시보드는 설계도 상태에서도 열린다(`campus.py serve`). 예시 연구동만 보이고 카드와 기록은 비어 있으며, 위 절차가 안내로 표시된다.

## 건설 직후: 중앙 부처부터

실제 연구의 목적과 실험 방법이 한곳에서 관리되어야 다른 연구동이 무엇을 왜 하는지 흔들리지 않는다. 그래서 모듈 연구동보다 중앙 부처를 먼저 꾸린다.

1. **에이전트가 질문으로 이끈다.** 연구자가 무엇을 정해야 하는지 몰라도 된다. 중앙 부처 [연구 방향](Central/docs/guide_research_direction.md)의 「현재 상태」에서 미정인 칸을 골라 한 번에 3~5개씩 묻고, 답을 받는 즉시 그 칸과 표에 옮긴 뒤 [결정 기록](Central/docs/log_direction_changes.md)에 남긴다. 답하지 않은 것은 추측해 채우지 않는다.
2. **순서**: 연구 목적과 범위 → 핵심 질문 → 자주 쓸 용어 → 가설(기각 조건 포함) → 실험 방법(프로토콜: 조건·절차·표본·판) → 그다음 모듈 연구동과 관계. 대시보드의 건설 단계 카드가 지금 정할 단계를 보여 준다(아래 6).
3. **모듈 연구동은 목적이 생긴 뒤에.** 연구 목적과 핵심 질문이 미정인데 새 연구동을 만들자고 하면, 먼저 그 둘을 묻자고 제안한다. 연구자가 그래도 먼저 만들자고 하면 만들고, 새 연구동 README와 결정 기록에 「중앙 부처 목적 미정 상태에서 만듦」을 남긴다.
4. **새 연구동을 만들 때마다** 역할과 목적을 질문 형식으로 묻고([연구동 신설 안내](researchcraft/docs/guide_new_department.md)), 그 연구동이 중앙 부처의 어느 질문·가설·프로토콜을 맡는지 잇는다.
5. **세션을 시작할 때마다** 중앙 부처의 「현재 상태」와 열린 결정을 보고, 미정이 남아 있으면 오늘 정할 만한 질문을 먼저 제안한다.
6. **건설 단계 카드로 한 단계씩.** 대시보드에 「건설 n/8 · …」 카드가 지금 단계 하나만 검토 필요로 뜬다(목적 → 핵심 질문 → 용어 → 가설 → 실험 방법 → 연구동 구성 → 관계·배경 → 운영). 연구자는 카드에 메모로 답하거나 승인·보류한다. 에이전트는 그 판단을 읽어 표와 결정 기록에 옮기고 `python Central/scripts/write_direction_cards.py`로 다음 단계 카드를 올린다.
7. **연구동은 적게 시작한다.** 필요한 만큼만 짓고, 한 연구동의 일이 커지면 그 안에서 모듈로 나눴다가 더 커지면 독립 연구동으로 쪼개자고 제안한다([적게 시작하고, 커지면 나눈다](researchcraft/docs/rules_campus_structure.md#적게-시작하고-커지면-나눈다)).

## 건설 뒤에도: 질문으로 이끈다

연구자가 무엇을 원하는지는 에이전트가 짐작하지 않고 **묻는다**. 건설이 끝난 뒤에도 계속 그렇다.

- 일을 시작하기 전에: 요청이 둘 이상으로 읽히면 「A와 B 중 어느 쪽인가요?」처럼 고를 수 있게 묻는다.
- 일을 마칠 때: 한 일을 짧게 말하고, **다음에 할 만한 것 2~3개를 질문으로** 제안한다(예: 「이 결과를 검토 카드로 올릴까요?」 「이 관계를 확인된 관계로 바꿀까요?」). 연구자가 고르기 전에는 그 일을 하지 않는다.
- 연구자가 「알아서」라고 하면 가장 작은 범위로 하고, 무엇을 골랐는지와 이유를 남긴다.
- 답을 기다리는 질문은 해당 부처 `docs/questions_<주제>.md`나 검토 카드(`comment` 판단)에 남겨, 다음 세션의 에이전트가 이어서 묻게 한다.

## 먼저 열 문서

1. 이 문서 → [`campus.json`](campus.json)에서 부처 목록과 역할을 본다.
2. 작업할 부처의 `AGENTS.md` → `README.md`. 다른 부처 문서는 필요한 항목만 연다. 전체 문서를 일괄 읽지 않는다.
3. 연구 방향이 필요하면 중앙 부처(`campus.json`에서 `kind: central`)의 `docs/guide_research_direction.md`.
4. 구조·화면·인계 규격이 필요하면 아래 표의 엔진 문서 하나만 연다.

| 알고 싶은 것 | 문서 |
|---|---|
| 부처를 만들고 나누고 잇는 방법 | [rules_campus_structure.md](researchcraft/docs/rules_campus_structure.md) |
| 「이런 연구동이 필요해」: 역할·목적 질문, 신설, 부처 안 모듈 | [guide_new_department.md](researchcraft/docs/guide_new_department.md) |
| 파일·폴더·산출물 이름 | [rules_file_naming.md](researchcraft/docs/rules_file_naming.md) |
| 에이전트 협업과 인계(핸드오프) | [rules_agent_collaboration.md](researchcraft/docs/rules_agent_collaboration.md) |
| 용어·온톨로지를 대화로 정하는 법 | [guide_ontology.md](researchcraft/docs/guide_ontology.md) |
| 검토 카드 형식·배치·선택·판단 | [contract_dashboard_cards.md](researchcraft/docs/contract_dashboard_cards.md) |
| 연구단지 배경·연구동 표시 규격 | [contract_campus_map.md](researchcraft/docs/contract_campus_map.md) |
| 관계(길)를 더하거나 배치를 바꿀 때 미관 점검 | [rules_campus_map_review.md](researchcraft/docs/rules_campus_map_review.md) |
| 대시보드 실행·관측·카드 만들기 예시 | [guide_dashboard.md](researchcraft/docs/guide_dashboard.md) |
| 이 뼈대를 빌려주고 받을 때 | [rules_skeleton_lending.md](researchcraft/docs/rules_skeleton_lending.md) |
| 원본 규약과 이 연구단지가 고친 규약 구분 | [rules_origin_and_local_changes.md](researchcraft/docs/rules_origin_and_local_changes.md) |
| 엔진 판별 변경 | [log_releases.md](researchcraft/docs/log_releases.md) |

## 엔진과 연구 내용의 경계

| 구역 | 소유 | 고치는 법 |
|---|---|---|
| `researchcraft/`, `.vscode/`, 루트 `AGENTS.md`·`CLAUDE.md`·`README.md`·`NOTICE`·`CITATION.cff`·`.gitignore` | ResearchCraft 원본 저장소(Jisoo Jung) | 원본 새 판은 `campus.py update --ref <판>`으로 받는다. 이 연구단지에 필요하면 연구자의 승인을 받아 고쳐 써도 된다. 고친 자리에 `[연구단지 수정 YYYY-MM-DD]` 표시를 남기고([구분 규칙](researchcraft/docs/rules_origin_and_local_changes.md)) `엔진:`으로 시작하는 commit에 이유를 적으면 `update`가 원본 변경과 합친다. 원본에도 있으면 좋을 변경·바라는 점은 원본 저장소 Issues(github.com/Gyepee/ResearchCraft)로 알려 주면 좋다(올리는 일은 연구자가 요청할 때만) |
| `campus.json` | 이 연구단지의 연구자 | 부처 등록·관계·색·배치 |
| 이 연구단지 고유 규약 | 이 연구단지의 연구자 | 중앙 부처 `AGENTS.md` 「이 연구단지의 추가 규칙」과 `docs/rules_<주제>.md`. 원본을 고치기보다 여기에 덧붙인다 |
| 각 부처 폴더 | 해당 부처 | 그 부처의 `AGENTS.md`를 따른다 |

## 권한과 보존

- 쓰기는 이 저장소 안에서만 한다. DB·실험노트·공유 저장소·GitHub·메일 등 외부·공유 상태 쓰기는 지금 요청이 대상과 범위를 명시했을 때만 한다. 승인은 그 작업에만 유효하다.
- 기술적으로 쓸 수 있다는 사실(권한·자격증명·마운트)은 승인이 아니다. 다른 사람의 작업·예약·기록을 지우거나 재시도하지 않는다.
- 원시 자료·완료 산출물·명세서를 덮어쓰지 않는다. 새 실행은 새 폴더에 쓰고 이전 실행을 참조한다.
- 비밀값(비밀번호·토큰)과 호스트 고유 경로는 Git에 넣지 않는다. 부처의 `outputs/`는 Git에 올리지 않는다(`.gitignore`).
- 로컬 원본은 원격 보존을 확인한 뒤에만 지운다. 미commit·미push 변경은 보존된 것이 아니다.
- 다른 에이전트의 변경을 덮어쓰지 않는다. 쓰기 직전에 최신 내용을 다시 읽는다.

## 상태를 섞지 않는다

생성 완료 ≠ 품질 통과 ≠ 분석 적격 ≠ 결과 채택. 업로드 완료와 등록 완료도 다르다. 하나를 다른 상태의 증거로 쓰지 않는다. 구현 예정과 실제 동작을 구분해 기록하고, 조회 실패를 자료 없음으로 기록하지 않는다. 수치를 추정해 채우지 않는다.

## 「검토」를 지시받으면

1. `python researchcraft/campus.py cards --department <부처> --status handled`로 사용자가 판단을 남긴 카드를 읽는다(`--status needs_review`는 아직 판단 전).
2. 판단대로 처리한다. 원인을 고쳤다면 그 카드를 만든 코드를 다시 돌려 카드를 갱신한다(`campus.json`의 `card_producers`).
3. `python researchcraft/campus.py resolve <판단 키…> --status resolved|needs_user --summary "..."`로 처리 기록을 남기고, 서술은 대상 부처 `docs/log_handoffs.md` 끝에 추가한다.

## 문서 언어

문서는 한국어로 쓴다. 영어는 바꾸면 안 되는 이름(코드 식별자·파일·경로·온톨로지 `term_id`·데이터 ID·장비/도구 고유명)에만 쓴다. 일반 단어를 영어로 고정해야 한다면 온톨로지에 올린다.

## 질문할 때

의미·신원·권한·소유가 불명확하면 추측해 채우지 않고 사용자에게 묻는다. 묻는 내용과 이유는 해당 부처 `docs/questions_<주제>.md`나 인계함에 남긴다.

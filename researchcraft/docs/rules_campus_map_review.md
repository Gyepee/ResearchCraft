# 규칙: 관계망(길) 미관 점검

> 원본: ResearchCraft (Jisoo Jung). 이 연구단지에서 고친 곳은 「연구단지 수정」 표시로 구분한다([구분 규칙](rules_origin_and_local_changes.md)).

ResearchCraft 엔진 규약. 대시보드 위쪽 연구단지 그림에서 **연구동 사이의 길·화살표·이름표**가 연구동을 가리거나 서로 엉키지 않게 하는 점검 절차다. 관계망은 연구자가 연구단지 구조를 한눈에 읽는 곳이라, 보기 흉하면 틀린 정보처럼 읽힌다. 관계를 더하거나 배치를 바꾼 에이전트가 이 점검까지 마쳐야 그 일이 끝난 것이다.

## 언제 하나

- `campus.json`에 연구동을 더하거나 빼거나 `slot`을 바꿀 때
- `relations`를 더하거나 고치거나 `status`를 바꿀 때
- `map_theme`을 바꾸거나, 엔진의 지도 코드(`dashboard/app.js`의 `layout`·`edgePath`·`placeLabels`, `dashboard/campus_themes.js`, `engine/campus_map.py`)를 고칠 때

## 에이전트가 하지 않는 것

- **길·선·이름표의 좌표를 손으로 그리지 않는다.** 길은 `relations`와 `slot`에서 계산된다. 보기 싫으면 관계나 칸을 바꾸지, 그림 코드를 그 연구단지 배치에 맞춰 고치지 않는다.
- **확인되지 않은 관계로 길을 내지 않는다.** 연구자가 확인하지 않은 관계는 `"status": "proposed"`로 적는다. 화면에는 길 없이 「확인 전 관계」 목록에만 보인다. 연구자가 확인하면 `status`를 `confirmed`로 바꾸고 중앙 부처 [결정 기록](../../Central/docs/log_direction_changes.md)에 남긴다.
- 연구자에게 묻지 않고 `slot`을 옮기지 않는다. 연구동의 자리도 연구자가 정한다.

## 관계를 적는 법

```json
{"from": "DataLibrary", "to": "SignalAnalysis", "kind": "flow"}
{"from": "Central", "to": "SignalAnalysis", "kind": "reference", "label": "실험 계획"}
{"from": "SignalAnalysis", "to": "BehaviorModel", "kind": "flow", "status": "proposed"}
```

| 칸 | 규칙 |
|---|---|
| `from`·`to` | `campus.json`의 폴더 이름 그대로. 자기 자신을 잇지 않는다 |
| `kind` | `flow`(자료가 넘어감, 실선 화살표) 또는 `reference`(계획·근거 참조, 점선 화살표). 길·실선·점선·화살표로 관계가 충분히 보인다 |
| `label` | 고를 일. 관계를 굳이 말로 붙이고 싶을 때만 14자 이하로. 없으면 선만 그린다 |
| `status` | 없거나 `confirmed`이면 길을 낸다. `proposed`이면 길을 내지 않는다. 확실하지 않으면 `proposed` |

- 두 연구동 사이 관계는 하나만. 양쪽으로 오가면 주된 방향 하나로 적고, 말로 붙일 게 있으면 이름표에 둘 다 적는다(예: 「사건 표·피드백」).
- `slot`은 `[열 0~2, 행 0 이상]`이고 두 연구동이 같은 칸에 있지 않다. 관계가 있는 연구동은 이웃 칸(옆 또는 위아래)에 두면 길이 곧고 짧다.

## 점검 순서

1. `python researchcraft/campus.py map-check` — 칸 겹침, 길이 다른 연구동 밑을 지남, 두 길이 같은 틈을 겹쳐 지남, 이름표가 길거나 둘 자리가 없음, 같은 두 연구동 사이 관계 둘. **오류 0건 · 주의 0건**이어야 한다. 「가로지름」은 참고(정보)다.
2. 문제가 있으면 `python researchcraft/campus.py map-check --suggest` — 중앙·대시보드 부처는 그대로 두고 나머지 연구동의 칸을 바꿔 본 가장 나은 배치를 보여 준다. 파일은 고치지 않는다.
3. 칸을 바꿔야 하면 연구자에게 질문으로 묻는다: 「`SignalAnalysis`를 [1,1]에서 [2,0]으로 옮기면 길이 다른 연구동 밑을 지나지 않습니다. 옮길까요?」 승인받은 뒤에만 `campus.json`을 고친다. 이름표가 길면 줄인 말을 제안하거나 이름표를 빼자고 묻는다.
4. 눈으로 확인한다. 브라우저를 쓸 수 있으면 대시보드를 잔디밭·우주 정거장 두 배경에서 각각 열어 본다(화면 위 배경 단추). 쓸 수 없으면 연구자에게 새로 고침을 부탁하고 아래 목록을 확인해 달라고 묻는다.
   - 길과 화살표가 관계가 있는 두 연구동만 잇는가
   - 길·선·이름표가 다른 연구동 패널을 가리지 않는가
   - 이름표끼리, 이름표와 다른 선이 겹치지 않는가
   - 확인 전 관계는 길 없이 연결선 아래 목록에만 있는가
5. 대시보드 부처 `docs/log_handoffs.md`에 바꾼 관계·칸과 점검 결과(오류·주의 건수, 눈으로 본 배경)를 남긴다.

대시보드도 점검 결과를 보인다. 문제가 있으면 연결선 아래에 「관계망 점검 n건」과 내용이 뜬다. `campus.py check`도 같은 내용을 주의·오류로 알린다.

## 지도 코드를 고칠 때

- 길·선·이름표 자리 계산은 화면(`dashboard/app.js`·`campus_themes.js`)과 점검(`engine/campus_map.py`) 두 곳에 같은 규칙으로 있다. **한쪽을 고치면 다른 쪽도 함께 고친다.** 그러지 않으면 점검은 통과하는데 화면이 깨진다.
- 고친 뒤 `campus.py selftest`와 `map-check`를 돌리고, 위 4번처럼 두 배경을 눈으로 본다. 예시 그림(`contract_campus_map.md` 「기준 이미지」)도 다시 찍는다.
- 엔진 코드이므로 [구분 규칙](rules_origin_and_local_changes.md)대로 표시하고 `엔진:` commit으로 남긴다. 원본에도 필요한 고침이면 원본 저장소 Issues로 알려 주면 좋다.

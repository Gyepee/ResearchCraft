# 안내: 대시보드 실행과 카드 만들기

> 원본: ResearchCraft (Jisoo Jung). 이 연구단지에서 고친 곳은 「연구단지 수정」 표시로 구분한다([구분 규칙](rules_origin_and_local_changes.md)).

ResearchCraft 엔진 안내. 필요한 것: Python 3.8 이상(표준 라이브러리만 사용), Git. 모든 명령은 저장소 루트에서 실행한다.

## 설계도와 건설

받아 온 ResearchCraft는 설계도(`campus.json`의 `status: blueprint`)다. `serve`만으로 대시보드가 열리고, 예시 연구동과 빈 카드 목록, 「에이전트와 함께 연구단지 건설을 시작하세요」 안내가 보인다. 건설은 [헌법의 건설 절차](../../AGENTS.md#건설-전-설계도-상태일-때-가장-먼저-확인)대로 에이전트가 경로를 묻고 확인받은 뒤 한다.

```bash
python researchcraft/campus.py build --path <연구자가 정한 절대 경로> --name "<연구단지 이름>"
```

- 대상 경로는 없거나 비어 있어야 한다. 상위 폴더는 있어야 한다. 설계도 안에는 지을 수 없다.
- 엔진·예시 부처·규약을 수정 시각까지 보존해 옮긴다. 설계도에서 시험한 `outputs/` 내용과 `.git`은 옮기지 않는다.
- 새 경로의 `campus.json`은 `status: built`와 건설 시각·엔진 판·원본 주소를 기록한다(호스트 고유 경로는 Git에 넣지 않으므로 기록하지 않는다). `git init`, `upstream` 등록, 지은 그대로의 첫 commit(로컬, Git 사용자 이메일이 설정돼 있을 때)까지 한다. push는 하지 않는다.

## 지어진 연구단지에서 처음 켜기

```bash
python researchcraft/campus.py check          # 등록부·구조·이름·온톨로지 점검
python researchcraft/campus.py serve           # http://127.0.0.1:8780 — 카드가 없으면 첫 대화 안내가 보인다
python researchcraft/campus.py refresh-cards  # (선택) 예시 가설·프로토콜 카드
python researchcraft/campus.py observe         # 첫 관측(이후 관측과 비교할 기준선)
```

포트는 `campus.json`의 `dashboard_port`(기본 8780)다. 다른 대시보드와 겹치면 이 값을 바꾸고 `.vscode/launch.json`의 주소와 `.vscode/settings.json`의 포트 이름표도 같이 바꾼다. VS Code로 원격 서버에 접속해 있으면 F5가 서버를 띄운 뒤 VS Code가 그 포트를 내 컴퓨터로 전달해야 열린다. 처음 한 번 「연결 거부」가 나오면 「포트」 탭에서 전달됐는지 확인하고 F5를 다시 누른다. 서버는 이 컴퓨터(127.0.0.1)에서만 열린다. 다른 컴퓨터에서 보려면 SSH 터널을 쓴다: `ssh -L 8780:127.0.0.1:8780 <서버>`. 판단 저장 요청은 화면이 받은 토큰과 같은 출처만 받는다.

### 배경 고르기

배경은 잔디밭과 우주 정거장 두 가지다. 화면 위 「잔디밭 · 우주 정거장」 단추로 그 브라우저에서 바로 바꿔 볼 수 있고, 연구단지의 기본값은 `campus.json`의 `"map_theme": "lawn"`(또는 `"station"`)으로 정한다. 연구동 패널과 카드는 두 배경에서 같다([화면 계약](contract_campus_map.md#배경-테마)).

## 연구단지를 다른 컴퓨터로 옮길 때

카드의 판은 파일 크기와 수정 시각(나노초)이다. 복사할 때 수정 시각이 바뀌거나 잘리면(`cp` 기본값, `tar`, 일부 공유 폴더) 모든 판단이 「이전 판」이 된다. 판단 기록은 남지만 카드는 다시 판단해야 한다. 옮길 때는 `rsync -a`처럼 수정 시각을 보존하는 방법을 쓰고, 옮긴 뒤 `campus.py cards --status handled`로 처리 대기 수가 그대로인지 확인한다.

## 정기 관측

워크스페이스 변화 추이는 관측이 쌓여야 그려진다. 예약 실행은 대시보드 부처의 스크립트와 기록을 쓴다(예시: `DataGovernance/scripts/run_scheduled_observation.sh`). cron 등록은 연구자의 승인 뒤에만 하고, 등록한 줄을 대시보드 부처 README에 적는다.

```cron
# ResearchCraft_observe — 매시 정각
0 * * * * cd /path/to/campus && python3 researchcraft/campus.py observe >> DataGovernance/outputs/observations/observe_cron.log 2>&1
```

## 카드를 만들기 전에: 자료 검토와 카드 설계서

이 연구단지를 쓰는 사람은 자료나 DB가 어떤 형식인지 모를 수 있다. 그래서 생산기 코드를 쓰기 전에 아래 네 단계를 거친다. 화면 디자인과 카드 규격([카드 계약](contract_dashboard_cards.md))은 바꾸지 않고, 그 규격의 칸에 무엇을 넣을지만 정한다.

1. **자료 형식 검토**: 에이전트가 자료를 읽기만 해서 요약한다.
   ```bash
   python researchcraft/campus.py survey-data <자료 폴더> --output <부처>/docs/facts_<자료>_format.md
   ```
   폴더 구성, 파일 종류별 수·용량, CSV 열과 행 수, JSON 구조, SQLite 표와 열을 적는다. 표준 라이브러리로 못 여는 형식(NWB·HDF5·Parquet·MATLAB 등)은 표시만 하고, 그 부처 환경에서 구조를 확인해 같은 문서 끝에 덧붙인다. 서버 DB는 접속 설정 파일의 내용(비밀번호)을 출력하지 않고, 표 구조를 관리자에게 받거나 읽기 전용 계정으로 조회한다.
2. **카드 설계서 초안**: 에이전트가 검토 결과로 `<부처>/docs/contract_<도구>_cards.md`를 아래 양식으로 쓴다. 모르는 칸은 「연구자 확인 필요」로 남긴다.
3. **연구자 확인**: 설계서를 연구자에게 보여 주고 대상·조건·검토 기준을 확정받는다. 의미(무엇이 조건이고 무엇이 정상인가)는 에이전트가 정하지 않는다. 새 용어는 중앙 부처 온톨로지에 먼저 올린다.
4. **생산기와 시험 카드**: 확정된 설계서대로 생산기를 쓰고 대상 1~2개로 카드를 만들어 대시보드에서 기준 이미지와 같은 순서로 보이는지 연구자와 확인한 뒤 `campus.json`의 `card_producers`에 등록한다.

### 카드 설계서 양식

```markdown
# 계약: <도구> 카드

상태: 초안 | 확정(YYYY-MM-DD 연구자 확인) · 자료 검토: facts_<자료>_format.md

| 카드 칸 | 넣을 것 | 자료 위치(파일·열·키·표) |
|---|---|---|
| `subject_id` | (예: 피험자 번호) | |
| `item_id` | (예: 세션 번호) | |
| `date` | (있으면) | |
| `condition` | (있으면) | |
| 대표 그림 | 대상 하나의 그림 한 장 | |
| `summary` 1~3 | 이름·단위 | |
| `details` | 글 줄 | |
| `parameters` | 실행 설정 | |
| `links` | 함께 볼 파일 | |
| `source` | 근거 결과 | |

## 검토 필요 조건

| `review.issue` | 조건(기준값) | 사람에게 묻는 것 | 허용 판단(`actions`) |
|---|---|---|---|
| | | | `hold` 등 |

## 연구자 확인이 필요한 점

- 
```

## 카드 만들기: 생산기 예시

부처의 `scripts/write_<대상>_cards.py`가 기존 결과를 읽어 카드를 쓴다. 엔진의 `write_card`만 쓴다.

```python
#!/usr/bin/env python3
"""outputs/plot_event_rates/의 완료 실행마다 카드를 한 장 쓴다."""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'researchcraft'))
from engine.cards import write_card  # noqa: E402

DEPT = 'SignalAnalysis'
for run in sorted((ROOT / DEPT / 'outputs' / 'plot_event_rates').glob('*/run_record.json')):
    record = json.loads(run.read_text(encoding='utf-8'))
    figure = run.parent / 'event_rate_overview.png'
    problems = record.get('quality_problems', [])
    write_card(
        ROOT, DEPT, 'plot_event_rates',
        {'subject_id': record['subject_id'], 'date': record['date'], 'item_id': record['run_id']},
        'needs_review' if problems else 'complete',
        title='사건 수 기준 미달' if problems else None,
        review={'issue': 'event_count_low', 'reasons': problems, 'actions': ['hold']} if problems else None,
        figure=figure.read_bytes() if figure.exists() else None, figure_name='card.png',
        summary=[{'label': '사건', 'value': record['events'], 'unit': '개'},
                 {'label': '길이', 'value': record['minutes'], 'unit': '분'}],
        details=[f"필터 {record['filter']}"],
        parameters={'설정 번호': record['settings_id'], '코드': record['commit'][:7]},
        links=[{'label': 'event_table.csv', 'path': f'{DEPT}/outputs/plot_event_rates/{run.parent.name}/event_table.csv'}],
        source=[f'{DEPT}/outputs/plot_event_rates/{run.parent.name}/run_record.json'],
    )
```

그리고 `campus.json`의 그 부처 항목에 등록한다.

```json
"card_producers": [{"tool": "plot_event_rates", "command": "python SignalAnalysis/scripts/write_event_rate_cards.py"}]
```

### 카드를 쓸 때 지킬 것

- 카드 한 장 = 대상 하나. 그림도 그 대상 하나만. 여러 대상을 겹친 그림은 `links`로 붙인다.
- 그림은 기존 결과 파일을 그대로 쓰거나, 기존 결과에서 다시 그린다. 계산을 다시 하지 않는다.
- 검토 사유(`reasons`)는 사람이 판단할 수 있게 구체적으로: 무엇이 기준과 얼마나 다른가.
- 시각처럼 매번 바뀌는 값을 카드에 넣지 않는다. 넣으면 같은 결과인데도 판이 바뀌어 이전 판단이 이전 판으로 밀린다.
- 실행 설정은 그림이 아니라 `parameters`에.
- 생산기를 고친 뒤 `campus.py check`와 대시보드에서 기준 이미지와 같은 순서로 보이는지 확인한다.

## 사람이 판단하고 에이전트가 이어받는 흐름

1. 연구자가 대시보드에서 카드(여러 장 가능)를 고르고 「내 판단 남기기」나 선택 막대의 판단 저장을 누른다. 카드는 처리 대기로 옮겨진다.
2. 「에이전트 요청 복사」로 복사한 글을 담당 부처 에이전트에게 붙여 넣는다.
3. 에이전트는 `campus.py cards --department <부처> --status handled`로 같은 목록을 읽고 처리한다.
4. 원인을 고쳤으면 `campus.py refresh-cards --department <부처>`로 카드를 다시 쓴다. 원본은 그대로 두고 끝났거나 사람 확인이 필요하면 `campus.py resolve <판단 키> --status resolved|needs_user --summary "..."`.
5. 연구자는 대시보드에서 「처리 완료」 또는 「에이전트 답」을 확인한다.

## 명령 요약

| 명령 | 하는 일 |
|---|---|
| `serve [--port N]` | 대시보드 |
| `observe` | 파일 수·용량·문서 변경 관측, 규약 점검 카드 |
| `cards [--department X] [--status needs_review\|handled\|complete\|resolved]` | 화면과 같은 기준의 카드 목록 |
| `resolve <키…> --status resolved\|needs_user --summary "…" [--report 경로]` | 처리 기록 |
| `check [--department X]` | 규약 점검(오류가 있으면 종료 코드 1) |
| `refresh-cards [--department X]` | 등록된 카드 생산기 실행 |
| `new-department <폴더> --label … --role …` | 새 부처 만들고 등록 |
| `version`, `update --ref <판>` | 엔진 판 확인·받기 |
| `map-check [--suggest]` | 관계망 미관 점검: 칸 겹침·길이 다른 연구동 밑을 지남·겹친 길·이름표 자리. `--suggest`는 더 나은 칸 배치를 보여만 준다([규칙](rules_campus_map_review.md)) |
| `engine-changes` | 이 연구단지에서 원본과 다르게 고친 엔진 파일과 commit 보기(읽기만) |
| `selftest` | 임시 폴더에서 카드·판단·처리·관측·점검 흐름 시험 |

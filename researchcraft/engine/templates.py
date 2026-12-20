"""새 부처(모듈) 만들기. EmptyModule도 이 틀로 만든 것이다.

부처 폴더는 README·AGENTS·CLAUDE와 docs·scripts·src·outputs 네 폴더로만 시작한다.
"""
from __future__ import annotations

from pathlib import Path

from . import registry

README = """# {folder}

「{label}」 연구동. {role}

## 왜 이 부처를 두는가

{why}

## 입출력

| 항목 | 내용 |
|---|---|
| 입력 | (정해지면 적는다. 다른 부처 산출물이면 그 경로와 계약 문서를 링크) |
| 출력 | `outputs/<도구>/<대상>_<YYYY-MM-DD>[_<조건>]/` |
| 실행 진입점 | (`scripts/`에 생기면 명령 한 줄씩 적는다) |
| 검토 카드 | (카드 도구 이름과 다시 쓰기 명령. `campus.json`의 `card_producers`에도 등록) |
| 부처 전용 용어 | (필요해지면 `docs/ontology_terms_local.csv`) |
| 받은 인계 | [docs/log_handoffs.md](docs/log_handoffs.md) |

## 모듈

부처 안 일이 여러 갈래면 네 폴더에 같은 이름의 모듈을 둔다([모듈 나누기](../researchcraft/docs/guide_new_department.md#부처-안에서-모듈-나누기)). 모듈을 더할 때마다 한 줄씩 적는다.

| 모듈 | 맡는 일 | 더한 날 · 연구자 확인 |
|---|---|---|
| (아직 없음) | | |

연구 목적·가설·프로토콜은 [중앙 부처](../{central}/README.md)가 정한다. 이 부처는 맡은 방법을 실행하고 결과와 한계를 기록한다.
"""

AGENTS = """# {folder} 작업 규칙

상위 [연구단지 헌법](../AGENTS.md)을 따른다. 이 부처의 화면 이름은 「{label}」, 역할은 「{role}」이다.
이 파일은 헌법의 승인·보존 경계를 완화하지 않는다. 더 엄격한 규칙만 추가한다.

## 시작할 때

1. 이 파일과 [README](README.md)를 읽는다. 다른 부처 문서는 필요한 항목만 연다.
2. 연구 목적·가설·프로토콜은 [중앙 부처의 연구 방향](../{central}/docs/guide_research_direction.md)에서 확인한다. 이 부처에서 새로 정하지 않는다.
3. 받은 일을 확인한다: [인계함](docs/log_handoffs.md)의 열린 항목, `python researchcraft/campus.py cards --department {folder}`의 처리 대기 카드.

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
- 용어: [메인 온톨로지](../{central}/docs/ontology_terms.csv)의 용어를 쓴다. 이 부처에만 필요한 용어가 생기면 [온톨로지 안내](../researchcraft/docs/guide_ontology.md)대로 `docs/ontology_terms_local.csv`를 만든다. 메인 용어를 다시 정의하지 않는다.
- 산출물: 새 실행은 새 폴더에 쓴다. 완료 산출물을 덮어쓰지 않는다. 입력·설정·코드·시작/종료·성공 여부를 실행 폴더에 남긴다.
- 사람 판단이 필요한 결과는 [카드 계약](../researchcraft/docs/contract_dashboard_cards.md)대로 카드로 남긴다. 판단은 대시보드에서 한다.
- 새 카드를 만들기 전에 자료 형식을 검토하고(`python researchcraft/campus.py survey-data <자료> --output docs/facts_<자료>_format.md`), [카드 설계서](../researchcraft/docs/guide_dashboard.md#카드를-만들기-전에-자료-검토와-카드-설계서)를 연구자에게 확인받는다.
- 상태를 섞지 않는다: 생성 완료 ≠ 품질 통과 ≠ 분석 적격 ≠ 결과 채택.
- 다른 부처의 파일을 고치지 않는다. 넘길 일은 [협업 규칙](../researchcraft/docs/rules_agent_collaboration.md)의 인계 형식으로 받는 부처의 `docs/log_handoffs.md` 끝에 추가한다.
- 작업을 마치면 바뀐 동작·근거 경로·검증 결과·남은 문제·다음 담당을 [인계함](docs/log_handoffs.md)에 남기고 `python researchcraft/campus.py check --department {folder}`를 돌린다.
- 의미·신원·권한이 불명확하면 추측해 채우지 않고 사용자에게 묻는다.
"""

CLAUDE = '@AGENTS.md\n'

HANDOFFS = """# 기록: {folder} 인계함

이 부처가 받는 일과 이 부처가 마친 일의 기록이다. 형식과 상태 값은 [협업 규칙](../../researchcraft/docs/rules_agent_collaboration.md#인계-기록-형식)을 따른다.
다른 부처의 에이전트는 이 문서 **끝에 절을 추가**만 한다. 남이 쓴 절을 고치지 않는다. 상태가 바뀌면 새 절을 추가해 이전 절을 가리킨다.

(아직 기록 없음)
"""


WHY_BLANK = """(연구자가 채운다. 아래 세 가지를 각각 한두 문장으로 적는다. 비어 있으면 `campus.py check`가 주의로 알린다.
에이전트는 [연구동 신설 안내](../researchcraft/docs/guide_new_department.md)의 질문으로 연구자에게 묻고, 답을 그대로 옮긴다.)

- 맡는 질문 또는 일: 이 부처가 없으면 누가 무엇을 못 하게 되는가.
- 다른 부처와 나누는 이유: 왜 기존 부처에 넣지 않고 따로 두는가(방법·자료·책임·실행 환경 중 무엇이 다른가).
- 끝나는 조건: 이 부처의 일이 끝났다고 보는 기준, 또는 계속 운영하는 이유."""


def why_text(purpose=None, split_reason=None, done_when=None):
    if not (purpose and split_reason and done_when):
        return WHY_BLANK
    return (f'- 맡는 질문 또는 일: {purpose}\n'
            f'- 다른 부처와 나누는 이유: {split_reason}\n'
            f'- 끝나는 조건: {done_when}')


def render(text, folder, label, role, central, why=WHY_BLANK):
    return text.format(folder=folder, label=label, role=role, central=central, why=why)


def new_department(root, folder, label, role, register=True, purpose=None, split_reason=None, done_when=None):
    root = Path(root)
    if not registry.FOLDER_NAME.match(folder):
        raise ValueError('폴더 이름은 대문자로 시작하는 영문·숫자 한 덩어리입니다(예: SignalAnalysis)')
    base = root / folder
    if base.exists():
        raise ValueError(f'{folder}가 이미 있습니다')
    data = registry.load(root)
    central = registry.central(data)
    for sub in ('docs', 'scripts', 'src', 'outputs'):
        (base / sub).mkdir(parents=True)
        if sub != 'docs':
            (base / sub / '.gitkeep').write_text('')
    why = why_text(purpose, split_reason, done_when)
    (base / 'README.md').write_text(render(README, folder, label, role, central, why), encoding='utf-8')
    (base / 'AGENTS.md').write_text(render(AGENTS, folder, label, role, central), encoding='utf-8')
    (base / 'CLAUDE.md').write_text(CLAUDE, encoding='utf-8')
    (base / 'docs' / 'log_handoffs.md').write_text(render(HANDOFFS, folder, label, role, central), encoding='utf-8')
    if register:
        data['departments'].append({'folder': folder, 'label': label, 'role': role, 'kind': 'module',
                                    'color': '#7f9e62', 'card_producers': []})
        registry.save(data, root)
    return base

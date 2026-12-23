# ResearchCraft (베타)

**만든 사람: Jisoo Jung** (GitHub [Gyepee](https://github.com/Gyepee)) · 이 뼈대나 아이디어를 가져다 쓰면 출처를 밝혀 주세요([NOTICE](NOTICE)).

> 베타 배포판(판 번호는 [`researchcraft/VERSION`](researchcraft/VERSION)). 한국어판만 있다. 규격과 명령은 정식판 전에 바뀔 수 있다.

연구 프로젝트를 **부처(폴더) 단위로 나누고, 사람의 판단과 에이전트의 일을 검토 카드로 잇는** 연구단지 뼈대다. 연구 주제와 무관하게 쓸 수 있도록, 실험실에서 운영 중인 연구단지 대시보드의 화면·카드·인계 규격만 떼어 냈다.

- 부처의 수·이름·관계, 연구 주제는 연구자가 정한다.
- 대시보드의 배경·연구동·검토 카드·선택·판단 흐름은 모든 연구단지에서 같다(엔진 `researchcraft/`, 판 관리).
- 연구 목적·가설·프로토콜·용어는 중앙 부처 하나가 안내한다.

엔진 판: [`researchcraft/VERSION`](researchcraft/VERSION) · 변경 기록: [log_releases.md](researchcraft/docs/log_releases.md)

## 구성

```text
AGENTS.md            헌법(모든 에이전트가 먼저 읽음)
campus.json          부처 등록부: 이름·역할·색·배치·관계·카드 생산기 (연구자 소유)
researchcraft/       엔진(원본이 판 관리, 연구단지에서 필요하면 고쳐 씀)
  campus.py            단일 명령 진입점
  engine/              카드·판단 기록·관측·규약 점검·서버 (Python 표준 라이브러리만)
  dashboard/           화면: 실험실 원본 CSS·픽셀 그림·글꼴 + 카드 배치·선택 막대
  docs/                규격과 규칙
Central/             중앙 부처 예시 — 연구 목적·가설·실험 방법(프로토콜)·메인 온톨로지
DataGovernance/      대시보드 부처 예시 — 자료 찾기·읽기의 시작점, 보존·쓰기 규칙, 판단·관측 기록
DataLibrary/         모듈 부처 예시 — 함께 읽는 자료와 자료 목록(연구자의 자료 방식에 맞춰 짓는다)
EmptyModule/         빈 모듈 부처 예시 — 새 부처의 출발점
```

부처 폴더는 `README.md`·`AGENTS.md`·`CLAUDE.md`와 `docs/`·`scripts/`·`src/`·`outputs/` 네 폴더로만 이루어진다. 각 부처 README 첫 절은 「왜 이 부처를 두는가」다.

## 빠른 시작

받아 온 이 폴더는 **설계도**다(`campus.json`의 `status: blueprint`). 대시보드는 바로 열린다.

```bash
python researchcraft/campus.py serve            # http://127.0.0.1:8780 — 「에이전트와 함께 연구단지 건설을 시작하세요」
```

그다음 이 폴더에서 에이전트(Claude Code·Codex 등)를 열고 「ResearchCraft 연구단지를 건설하자」라고 말한다. 에이전트가 어느 경로에 지을지 묻고, 확인을 받으면 전체를 그 경로로 옮겨 짓는다.

```bash
python researchcraft/campus.py build --path /home/<사용자>/Workspace/<연구단지 이름> --name "<연구단지 이름>"
cd /home/<사용자>/Workspace/<연구단지 이름>
python researchcraft/campus.py check            # 규약 점검
python researchcraft/campus.py serve            # 지어진 연구단지
python researchcraft/campus.py selftest         # 흐름 시험(임시 폴더에서)
```

Python 3.8–3.13에서 시험했다. 외부 패키지 없음.

## 규칙 문서

| 문서 | 내용 |
|---|---|
| [rules_campus_structure.md](researchcraft/docs/rules_campus_structure.md) | 부처 만들기·나누기·이름 바꾸기·관계, 폴더 구조, 실행 기록 |
| [guide_new_department.md](researchcraft/docs/guide_new_department.md) | 연구동 신설: 역할·목적 질문, 만들기, 부처 안 모듈 |
| [rules_file_naming.md](researchcraft/docs/rules_file_naming.md) | 내용이 드러나는 파일·폴더 이름 |
| [rules_agent_collaboration.md](researchcraft/docs/rules_agent_collaboration.md) | 에이전트 역할, 인계(핸드오프) 통로와 형식 |
| [guide_ontology.md](researchcraft/docs/guide_ontology.md) | 용어를 대화로 정하고 메인·부처 온톨로지로 관리 |
| [contract_dashboard_cards.md](researchcraft/docs/contract_dashboard_cards.md) | 검토 카드 형식·배치·선택·판단·처리 |
| [contract_campus_map.md](researchcraft/docs/contract_campus_map.md) | 연구단지 배경·연구동 표시·추이·기간별 검토 |
| [rules_campus_map_review.md](researchcraft/docs/rules_campus_map_review.md) | 관계(길)·배치를 바꿀 때 미관 점검(`map-check`), 확인 전 관계는 길 없음 |
| [guide_dashboard.md](researchcraft/docs/guide_dashboard.md) | 실행, 정기 관측, 카드 생산기 예시 |
| [guide_station_skin.md](researchcraft/docs/guide_station_skin.md) | 픽셀 우주정거장 스킨(ABYSS Station) 켜기·설정 |
| [guide_lagoon_skin.md](researchcraft/docs/guide_lagoon_skin.md) | 석호 연구 도시 스킨 켜기, 건물 배치, 새 연구동 계획 |
| [rules_skeleton_lending.md](researchcraft/docs/rules_skeleton_lending.md) | 빌려주기·받기, 판 관리, 새 판 받기(`campus.py update`) |

## 권리

ResearchCraft는 **Jisoo Jung**이 설계하고 배포한다. 이 저장소에는 아직 라이선스가 없으므로 원 저작자의 허락 없이 복제·배포할 수 없다. 허락을 받아 연구단지를 짓거나 아이디어·규격을 가져다 쓸 때는 [`NOTICE`](NOTICE)를 지우지 말고 「ResearchCraft — Jisoo Jung」으로 출처를 밝힌다. 인용 정보는 [`CITATION.cff`](CITATION.cff). 글꼴 `researchcraft/dashboard/fonts/NotoSansKR.woff`는 SIL Open Font License(`OFL.txt`)를 따른다.

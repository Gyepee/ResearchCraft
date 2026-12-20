# 규칙: 뼈대를 빌려주고 받기

> 원본: ResearchCraft (Jisoo Jung). 이 연구단지에서 고친 곳은 「연구단지 수정」 표시로 구분한다([구분 규칙](rules_origin_and_local_changes.md)).

ResearchCraft를 다른 연구(완전히 다른 성격의 프로젝트 포함)에 빌려줄 때의 규칙이다. 빌려주는 쪽 = ResearchCraft 원본 저장소 관리자, 빌려 가는 쪽 = 새 연구단지의 연구자와 그 에이전트.

## 무엇을 빌려주나

| 빌려주는 것(엔진, 판 관리) | 빌려주지 않는 것 |
|---|---|
| `researchcraft/` 전체: 카드·판단·관측·점검 코드, 대시보드 화면·그림·글꼴, 규격 문서, 기준 이미지 | 원래 연구실의 자료·산출물·판단 기록·실험노트 |
| 루트 `AGENTS.md`·`CLAUDE.md`·`README.md`·`.gitignore` | 원래 연구실의 연구 주제·가설·부처 이름 |
| 예시 부처 네 개(`Central`·`DataGovernance`·`DataLibrary`·`EmptyModule`)의 틀과 예시 행 | 비밀값, 서버 주소, 개인 계정 정보 |

예시 부처는 출발점일 뿐이다. 빌려 간 쪽이 이름·역할·수·관계를 모두 바꾼다.

## 판(버전) 관리 — 빌려주는 쪽

- 엔진 판은 `researchcraft/VERSION`의 `주.부.수`(베타는 `주.부.수-beta.N`). 같은 판 번호의 Git 태그 `v주.부.수`를 원본 저장소에 붙인다.
  - 수(patch): 화면 글귀·버그 수정, 규격 변화 없음.
  - 부(minor): 기능 추가, 기존 카드·기록과 호환.
  - 주(major): 카드 형식(`schema`)·판단 기록·`campus.json` 형식이 호환되지 않게 바뀜. 옮기는 방법을 반드시 함께 적는다.
- 판을 올릴 때마다 [판별 기록](log_releases.md)에 바뀐 점·빌려 간 쪽이 할 일·호환 여부를 적는다.
- 판을 내기 전: `python researchcraft/campus.py selftest`, `check`, 대시보드를 열어 기준 이미지와 카드 배치를 비교한다.
- 엔진 밖(예시 부처)은 새 판에서 바꾸지 않는 것을 원칙으로 한다. 빌려 간 쪽은 예시 부처를 이미 자기 것으로 바꿨기 때문이다. 예시를 바꿔야 하면 판별 기록에 「손으로 옮길 것」으로 적는다.

### 실험실 연구단지의 화면이 바뀌었을 때

실험실 쪽 원본과 ResearchCraft 파일의 대응:

| 실험실 연구단지(DataGovernance `src/research_campus/`) | ResearchCraft | 옮기는 법 |
|---|---|---|
| `campus.css`, `qc_cards.css`, `index.html`의 `<style>` | `dashboard/campus.css`, `qc_cards.css`, `base.css` | 통째로 복사(맨 위 출처 주석 한 줄만 유지, `base.css`는 글꼴 주소를 `/static/fonts/…`로) |
| `campus.js`의 `building`·`reviewFire`·`campusLandscape`·`campusRoads` | `dashboard/campus_art.js` | 함수 부분만 그대로 복사 |
| `card_layout.js`의 `layoutCard`·`selectionBar` | `dashboard/card_layout.js` | 동작을 비교해 옮긴다. 실험실 전용 표기(동물 번호·조건 이름 강조 등)는 빼고 일반화 |
| `fonts/NotoSansKR.woff`, `OFL.txt` | `dashboard/fonts/` | 통째로 복사 |
| 카드 기준 이미지(`docs/operations/research_campus/card_layout_*.png`) | `docs/` | 같은 배치를 가상 예시 자료로 다시 찍어 새 날짜 이름으로 추가, 계약 문서 링크 갱신(연구실 화면은 넣지 않는다) |
| 카드 계약·화면 결정 | `docs/contract_dashboard_cards.md`, `contract_campus_map.md` | 결정을 일반화해 반영 |

옮긴 뒤 판을 올리고(보통 수 또는 부), 판별 기록에 「실험실 연구단지 YYYY-MM-DD 화면 반영」을 적고, 태그를 붙여 push한다.

## 받아 가기 — 빌려 가는 쪽

1. 원본 저장소 github.com/Gyepee/ResearchCraft(공개)에서 받는다. 원본 저장소의 `main`에 직접 push하지 않는다(제안은 아래 「공동 연구자와 함께 쓸 때」).
2. 설계도를 받는다: `git clone <ResearchCraft 주소> ResearchCraft` (특정 판: `git clone --branch v0.1.0-beta.1 …`).
3. 설계도 폴더에서 에이전트에게 건설을 맡긴다. 에이전트가 경로를 묻고, 연구자가 확인하면 `campus.py build --path <경로>`로 전체를 옮겨 짓는다. 새 경로에는 새 Git 이력이 시작되고(지은 그대로를 첫 commit으로 남김), 원본이 `upstream`으로 등록된다. 자기 원격 저장소가 있으면 `git remote add origin <주소>`.
4. 새 경로의 `campus.json`에서 부처 이름·역할·색을 정하고 예시 부처 폴더 이름을 바꾼다([구조 규칙](rules_campus_structure.md#부처-이름-바꾸기)).
5. 중앙 부처 `docs/`의 예시 행(가설 `H000`, 프로토콜 `P000`)을 지우고 연구 방향 대화를 시작한다.
6. `check`·`selftest`를 돌리고 첫 `observe`를 한다.

## 새 판 받기 — 빌려 간 쪽

```bash
python researchcraft/campus.py update --ref v0.2.0 --dry-run   # 바뀔 엔진 파일 보기
python researchcraft/campus.py update --ref v0.2.0             # 엔진 파일만 받기
python researchcraft/campus.py selftest && python researchcraft/campus.py check
git add -A researchcraft .vscode AGENTS.md CLAUDE.md README.md NOTICE CITATION.cff .gitignore && git commit -m "ResearchCraft v0.2.0"
```

- `update`는 엔진 경로(`researchcraft/`, `.vscode/`, 루트 `AGENTS.md`·`CLAUDE.md`·`README.md`·`NOTICE`·`CITATION.cff`·`.gitignore`)만 바꾼다. 마지막 commit과 비교하므로 commit이 하나도 없으면 멈춘다. 받을 엔진 경로 목록은 `researchcraft/ENGINE_PATHS`(지금 판과 받을 판의 목록을 합침)다. 원본 관리자는 엔진 파일을 루트에 새로 둘 때 이 목록과 `update.py`의 `UPSTREAM_PATHS`를 함께 고친다(`selftest`가 둘이 같은지 확인). `campus.json`과 부처 폴더는 건드리지 않는다.
- 엔진 파일에 commit하지 않은 변경이 있으면 멈춘다. 고친 것이라면 이유를 적어 commit한 뒤 다시 돌린다.
- 이 연구단지에서 고쳐 commit한 엔진 파일은 덮어쓰지 않는다. 지금 판의 원본 태그와 비교해 원본 변경과 3-way로 합치고, 합칠 수 없는 파일(충돌·그림 같은 이진 파일)은 그대로 두고 목록으로 알린다. `--dry-run`으로 어느 파일이 받음·합침·남김인지 먼저 본다.
- `git pull upstream main`으로 저장소 전체를 합치지 않는다. 예시 부처와 충돌한다.
- 주 판이 바뀌면 판별 기록의 옮기는 방법을 먼저 읽는다.

## 빌려 가는 쪽이 지킬 것

- 빌려주는 것은 **모듈화된 연구단지의 생각과 그 규격**이다. 연구단지에 더 필요한 변경(화면·카드·규약·엔진 코드)은 해도 된다. 고친 이유를 commit에 남기면 원본 새 판을 받을 때 합쳐진다.
- 원본 저장소에도 있으면 좋을 변경이나 바라는 점은 원본 저장소 Issues(github.com/Gyepee/ResearchCraft)로 알려 주면 좋다. 여러 연구단지에 쓸모 있는 변경은 원본 새 판에 반영한다.
- 카드는 엔진의 `write_card`로만 쓴다. 판단 기록 파일(`review_records/`)을 손으로 고치지 않는다.
- 이름 규칙·폴더 네 개·온톨로지 규칙을 따른다. 이 연구단지만의 추가 규칙은 중앙 부처 `AGENTS.md`와 `docs/rules_<주제>.md`에 둔다.
- 원본의 이름(ResearchCraft), 만든 사람 표기(루트 `NOTICE`·`CITATION.cff`·`README.md`의 Jisoo Jung), 글꼴 고지(`dashboard/fonts/OFL.txt`)를 지우지 않는다. 이 뼈대나 그 아이디어·규격을 다른 곳에 소개하거나 고쳐 내놓을 때는 「ResearchCraft — Jisoo Jung」으로 출처를 밝힌다.
- 원래 연구실의 자료·기록을 요청하거나 가정하지 않는다.

## 공동 연구자와 함께 쓸 때 — 변경 추적

빌려 간 쪽이 공동 연구자이면 엔진을 포함해 필요한 것은 고쳐 쓰게 둔다. 원본 관리자는 아래 세 가지로 무엇이 바뀌었는지 본다. 자동으로 원본에 알리는 장치는 두지 않는다(연구 내용이 원본 쪽으로 새지 않게).

| 무엇을 | 어떻게 | 원본 관리자가 보는 곳 |
|---|---|---|
| 연구단지 전체(연구 내용 포함) | 공동 연구자가 자기 연구단지를 GitHub **비공개** 저장소로 올리고 원본 관리자(`Gyepee`)를 Collaborator로 초대한다 | 그 저장소의 커밋·브랜치. 바꿀 때마다 push하면 그대로 보인다 |
| 원본과 달라진 엔진 파일 | 연구단지에서 `python researchcraft/campus.py engine-changes`(읽기만) | 지금 판의 원본 태그와 다른 엔진 파일 목록, 그 파일을 바꾼 commit |
| 원본에 넣고 싶은 변경 | 원본 저장소를 **Fork**해 `contrib/<이름>_<주제>` 브랜치로 올리고 Pull request를 연다. 바라는 점만 있으면 Issues | 원본 저장소의 Pull requests·Issues. 받아들인 변경은 새 판으로 낸다 |

- 엔진을 고친 commit은 메시지 첫머리에 `엔진:`을 붙인다(예: `엔진: 카드에 단위 표시 추가`). `engine-changes`와 커밋 목록에서 바로 구분된다.
- 공동 연구자에게 원본 저장소 쓰기 권한을 주는 방식도 된다. 그때는 `main` 보호(Settings → Branches → Pull request 필수)를 켜고 브랜치로만 올리게 한다.

## 빌려주기 전 확인 — 빌려주는 쪽

- 저장소 공개 범위(비공개 초대 / 기관 내부 / 공개)와 빌려 가는 사람의 권한(읽기만).
- 공개하거나 기관 밖에 줄 때: 라이선스와 권리자 표기, 고용·근무 계약상 코드 권리, 글꼴 등 외부 자산 고지를 먼저 정한다. 지금 판에는 라이선스 파일이 없다(=허락 없이 재사용 불가가 기본).
- 엔진·문서에 원래 연구실의 자료·식별자·서버 경로·개인 이메일이 없는지 검사한다: `git grep -nE "<연구실 식별자 패턴>|@<기관 도메인>|/home/"`. 기준 이미지는 원래 연구실 화면을 쓰지 않고 가상 예시 자료로 찍는다(`*_example_<날짜>.png`).
- Git 커밋 작성자 정보에 개인 이메일이 들어가므로, 공개할 때는 공개용 주소로 커밋하거나 새 이력으로 시작한다.

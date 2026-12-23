# 안내: 픽셀 우주정거장 스킨(ABYSS Station)

> 원본: ResearchCraft (Jisoo Jung). 이 연구단지에서 고친 곳은 「연구단지 수정」 표시로 구분한다([구분 규칙](rules_origin_and_local_changes.md)).

기본 대시보드 위에 얹는 픽셀아트 화면이다. 건물을 누르면 그 연구동의 카드와 보고서가 열리고, 카드 판단은 기본 대시보드와 같은 기록에 저장된다. 화면만 바뀌므로 언제든 되돌릴 수 있다.

## 켜고 끄기

`campus.json`에 한 줄을 더하고 대시보드를 다시 켠다.

```json
"skin": "abyss_station"
```

| 주소 | 화면 |
|---|---|
| `/` | `skin`이 `abyss_station`이면 우주정거장, 없거나 `classic`이면 기본 대시보드 |
| `/station` | 우주정거장(설정과 관계없이 미리 볼 수 있음) |
| `/classic` | 기본 대시보드(항상) |

## 받는 법

처음 짓는다면 그대로 받아 평소처럼 건설한다.

```bash
git clone -b contrib/sukki_cute-dashboard https://github.com/Gyepee/ResearchCraft.git ResearchCraft
```

이미 지은 연구단지(v0.1.0-beta.5)라면 엔진만 받는다. 부처 폴더와 `campus.json`은 바뀌지 않는다.

```bash
git remote add skin https://github.com/Gyepee/ResearchCraft.git
python researchcraft/campus.py update --remote skin --ref skin/contrib/sukki_cute-dashboard --dry-run
python researchcraft/campus.py update --remote skin --ref skin/contrib/sukki_cute-dashboard
python researchcraft/campus.py selftest
```

## 건물과 연구동

가운데 본부는 중앙 부처(`kind: central`), 오른쪽 아래 전산시설은 대시보드 부처(`kind: dashboard`)다. 나머지 네 건물에는 모듈 부처가 등록 순서로 들어간다. 다섯 번째 모듈부터는 건물 없이 「Research」 목록에 나온다. 자리를 직접 정하려면 `station.places`에 적는다.

| 이름 | 건물 |
|---|---|
| `observatory` | 왼쪽 위 천문대 |
| `dnalab` | 오른쪽 위 DNA 연구실 |
| `dome` | 왼쪽 바다 돔 |
| `hangar` | 오른쪽 격납고 |

## 설정(모두 선택)

```json
"station": {
  "name": "우리 연구기지",
  "greeting": "어서 와요!",
  "places": {"dome": "SignalAnalysis"},
  "reports": [
    {"id": "001", "title": "첫 분석", "department": "SignalAnalysis", "path": "SignalAnalysis/docs/facts_first_run.md"}
  ],
  "slurm": {"partition": "base", "qos": "normal", "job_cpu": 32, "job_ram_gib": 175}
}
```

- `reports`의 `path`는 부처의 `docs/`나 `outputs/` 안이어야 한다(256 KB 이하의 글 파일).
- `slurm`이 있을 때만 전산시설이 내 계정의 한도와 대기열을 읽는다. `job_cpu`·`job_ram_gib`는 「몇 건 더 돌릴 수 있나」를 세는 작업 한 건의 크기다. 작업을 내거나 지우지 않는다.

## 연구 질문과 근거 표(선택)

중앙 부처 `docs/`에 두면 「Hypotheses」와 각 연구동에 나온다. 가설은 원래 있는 `research_hypotheses.csv`를 읽는다. 아래 표는 탭으로 나눈다. 없는 표는 건너뛴다.

| 파일 | 열 |
|---|---|
| `questions_station.tsv` | `id` `link`(가설 id) `priority`(`high`·`medium`·`low`·`parked`) `ko` `en` `voice` `alternative` |
| `portfolio.tsv` | `id` `kind` `title` `links`(id를 빈칸으로 나눔) `source` |
| `portfolio_history.tsv` | `date` `id` `event` `detail` |
| `hypothesis_context.tsv` | `id` `rival` `gap` `next` |
| `hypothesis_evidence.tsv` | `record` `date` `hypothesis` `source` `relation` `locator` `limit` `supersedes` |

`portfolio.tsv`의 `id` 첫 글자가 종류다: `N` 메모, `E` 근거, `T` 작업, `D` 판단(카드의 `subject_id`), `A` 자산, `L` 문헌. `T001`은 `reports`의 `id` `001`과 이어진다. `relation`은 `supports`·`challenges`·`mixed`·`limitation`·`context`·`unreviewed`·`withdrawn` 중 하나다. 화면에서 고른 우선순위는 중앙 부처 `outputs/question_priorities.tsv`에 추가만 한다.

## 그림 바꾸기

배경은 `researchcraft/dashboard/station/world.png`(1672×941) 한 장이다. ABYSS 로고, NEREID와 메뉴 글자는 그림에 들어 있어 `station.name`을 바꿔도 그대로다. 바꾸려면 같은 크기의 그림으로 갈고, 건물 위치가 달라지면 `station/index.html`의 `data-place` 윤곽과 `station.js`의 메뉴 좌표를 맞춘다. 이 그림은 이미지 생성 AI로 만들었고, 그 출처 정보(C2PA)가 파일에 들어 있다.

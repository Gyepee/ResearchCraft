# 규칙: 파일과 폴더 이름

> 원본: ResearchCraft (Jisoo Jung). 이 연구단지에서 고친 곳은 「연구단지 수정」 표시로 구분한다([구분 규칙](rules_origin_and_local_changes.md)).

ResearchCraft 엔진 규약. 목표는 하나다: **이름만 보고 무엇이 들어 있는지 알 수 있게 한다.** `campus.py check`와 관측 때 쓰이는 규약 점검 카드가 이 규칙으로 후보를 찾는다(고치지는 않는다).

## 공통

- 소문자 영문·숫자·밑줄(`_`)만 쓴다. 날짜 안의 하이픈과 데이터 ID 안의 하이픈은 허용한다.
- 의미 있는 두세 단어를 밑줄로 잇는다. 무엇을(대상) + 무엇이(내용/동작) 드러나야 한다.
- 날짜는 항상 `YYYY-MM-DD`.
- 금지: 내용을 알 수 없는 이름 `test`, `tmp`, `temp`, `new`, `final`, `old`, `copy`, `backup`, `data`, `file`, `script`, `result(s)`, `output`, `misc`, `untitled`, 숫자만, 그리고 `_final2`, `_copy`, `_new` 같은 꼬리.
- 판(버전)은 이름 꼬리가 아니라 날짜·조건 폴더나 Git으로 구분한다.

## 종류별

| 종류 | 형식 | 좋은 예 | 나쁜 예 |
|---|---|---|---|
| 부처 폴더 | 대문자로 시작하는 영문 한 덩어리 | `SignalAnalysis` | `signal-analysis`, `Dept1` |
| md 문서 | `<종류>_<주제>.md` | `contract_event_table.md` | `notes.md`, `README2.md` |
| 실행 진입점(`scripts/`) | `<동사>_<대상>.py` | `write_session_cards.py`, `check_event_table.py` | `run.py`, `main.py`, `analysis.py` |
| 구현(`src/`) | 다루는 대상·기능 | `event_table_reader.py`, `spike_filters/` | `utils2.py`, `helpers_new.py` |
| 표·자료 | `<내용>_<대상>[_<날짜>].<확장자>` | `research_hypotheses.csv`, `trial_counts_s01_2026-03-02.csv` | `data.csv`, `table_final.xlsx` |
| 산출물 도구 폴더 | `outputs/<도구>/` 소문자·밑줄 | `outputs/plot_event_rates/` | `outputs/Results/` |
| 실행 폴더 | `<대상>_<YYYY-MM-DD>[_<조건>]` | `s01_2026-03-02_baseline` | `run3`, `latest` |
| 검토 카드 폴더 | 카드 계약의 신원 규칙 | `s01_2026-03-02_run1` | 자동 생성되므로 손으로 만들지 않음 |

예외 이름: 도구가 찾는 `README.md`, `AGENTS.md`, `CLAUDE.md`, 파이썬의 `__init__.py`, `.gitkeep`.

## md 문서의 종류와 첫 제목

| 종류 | 뜻 | 첫 줄 |
|---|---|---|
| `rules` | 지켜야 할 규칙 | `# 규칙: <주제>` |
| `facts` | 측정·확인된 사실(날짜 포함) | `# 사실: <주제>` |
| `guide` | 절차·사용법 | `# 안내: <주제>` |
| `contract` | 자료 형식·이름 계약(생산자와 소비자가 지킴) | `# 계약: <주제>` |
| `questions` | 열린 질문과 정할 일 | `# 질문: <주제>` |
| `log` | 쌓아 가는 기록(끝에 추가) | `# 기록: <주제>` |

## 이미 있는 이름

- 완료 산출물·데이터 ID의 이름은 보기 좋게 하려고 바꾸지 않는다.
- 잘못된 이름이 역할을 오해하게 만들 때만 바꾸고, 그 전에 그 경로를 읽는 코드·문서를 찾는다. 바꾼 경로는 해당 부처 `docs/log_handoffs.md`에 이전→새 경로로 남긴다.

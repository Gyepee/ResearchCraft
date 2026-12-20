# 안내: 이 연구단지의 대시보드 운영

엔진 사용법은 [대시보드 안내](../../researchcraft/docs/guide_dashboard.md)에 있다. 이 문서는 이 연구단지에서 정한 운영 값만 적는다. 정해지지 않은 값은 「미정」으로 둔다.

| 항목 | 값 |
|---|---|
| 대시보드를 여는 컴퓨터 | 미정 |
| 포트 | 8780(`campus.json`의 `dashboard_port`) |
| 정기 관측 | 미정(정하면 `scripts/run_scheduled_observation.sh`를 cron에 등록, README에 기록) |
| 카드 생산기 일괄 실행 | 필요할 때 `python researchcraft/campus.py refresh-cards` |
| 엔진 판 | `python researchcraft/campus.py version` |
| 엔진 원본 저장소(`upstream`) | 미정(빌려준 쪽에게 받은 주소) |

## 자주 하는 일

```bash
python researchcraft/campus.py serve                      # 화면
python researchcraft/campus.py observe                    # 지금 관측
python researchcraft/campus.py cards --status needs_review # 아직 판단 전인 카드
python researchcraft/campus.py check                      # 규약 점검
```

## 문제가 생겼을 때

- 화면 아래 「읽지 못한 카드」: 카드 경로와 오류를 그 부처 인계함에 보낸다. 카드 규격은 [카드 계약](../../researchcraft/docs/contract_dashboard_cards.md).
- 「저장 안 됨 · 카드 근거가 바뀌었습니다」: 카드가 다시 쓰인 것이다. 새로고침 뒤 새 판을 보고 다시 판단한다.
- 추이가 비어 있음: 관측이 두 번 이상 있어야 그려진다.

#!/usr/bin/env bash
# 정기 관측: 등록된 카드 생산기를 돌리고 관측한다. cron 등록은 연구자 승인 뒤에만(README 「등록된 예약 작업」에 기록).
# 사용: DataGovernance/scripts/run_scheduled_observation.sh  (어느 위치에서 실행해도 저장소 루트로 이동한다)
set -euo pipefail
cd "$(dirname "$0")/../.."
PYTHON_BIN="${PYTHON_BIN:-python3}"
mkdir -p DataGovernance/outputs/observations
{
  echo "=== $(date -Iseconds)"
  "$PYTHON_BIN" researchcraft/campus.py refresh-cards || echo "카드 생산기 일부 실패(관측은 계속)"
  "$PYTHON_BIN" researchcraft/campus.py observe
} >> DataGovernance/outputs/observations/scheduled_observation.log 2>&1

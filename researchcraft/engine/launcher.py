"""F5(VS Code)·명령줄에서 대시보드를 바로 여는 준비: 서버가 없으면 뒤에서 띄우고 응답을 확인한다.

    python researchcraft/campus.py open [--port 8780]

같은 포트에 이 연구단지의 서버가 이미 있으면 그대로 쓴다. 다른 연구단지나 다른 서비스가 쓰고 있으면 멈춘다.
서버 기록: <대시보드 부처>/outputs/dashboard_server.log
"""
from __future__ import annotations

import json
import subprocess
import sys
import time
import urllib.request
from pathlib import Path

from . import registry


def probe(port):
    try:
        with urllib.request.urlopen(f'http://127.0.0.1:{port}/api/state', timeout=2) as response:
            return json.load(response)
    except Exception:  # 연결 거부·시간 초과·다른 서비스
        return None


def open_dashboard(port=8780):
    root = registry.root().resolve()
    current = probe(port)
    if current is None:
        log = root / registry.dashboard_owner() / 'outputs' / 'dashboard_server.log'
        log.parent.mkdir(parents=True, exist_ok=True)
        with open(log, 'ab') as handle:
            subprocess.Popen([sys.executable, str(root / 'researchcraft' / 'campus.py'), 'serve', '--port', str(port)],
                             cwd=root, stdout=handle, stderr=handle, stdin=subprocess.DEVNULL, start_new_session=True)
        for _ in range(40):
            time.sleep(0.25)
            current = probe(port)
            if current is not None:
                break
        else:
            raise RuntimeError(f'대시보드를 띄우지 못했습니다. {log}를 확인하세요.')
        # 원격(Remote-SSH 등) VS Code가 새 포트를 감지해 포워딩할 시간을 준다.
        print(f'http://localhost:{port}', flush=True)
        time.sleep(3)
    if current.get('root') != str(root):
        raise RuntimeError(f"포트 {port}를 다른 서비스나 다른 연구단지({current.get('root', '알 수 없음')})가 쓰고 있습니다. "
                           f'--port로 다른 포트를 쓰거나 그 서버를 먼저 닫으세요.')
    print(f"연구단지 대시보드 준비 완료 · {current['campus'].get('campus_name')} · ResearchCraft {current.get('version')}")
    print(f'http://localhost:{port}')
    print('VS Code에서는 F5로 열고 Shift+F5로 닫습니다(서버는 계속 떠 있음).')
    print(f'원격 접속에서 「연결 거부」가 나오면 VS Code 아래 「포트」 탭에서 {port}가 전달(포워딩)됐는지 확인하고 F5를 다시 누르세요.')

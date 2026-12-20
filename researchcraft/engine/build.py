"""연구단지 건설: 설계도(받아 온 ResearchCraft)를 연구자가 정한 경로로 통째로 옮겨 짓는다.

    python researchcraft/campus.py build --path <절대 경로> [--name "연구단지 이름"]

- 경로는 에이전트가 연구자에게 먼저 묻고 확인받는다. 추측하지 않는다.
- 대상 경로가 없거나 비어 있어야 한다. 이미 무엇이 있으면 멈춘다(덮어쓰지 않음).
- 엔진·예시 부처·규약을 모두 옮긴다. 시험 산출물(outputs 안)과 .git은 옮기지 않는다.
- 새 경로에서 `git init`을 하고, 설계도의 원본 저장소 주소를 `upstream`으로 등록한다(엔진 업데이트용).
- 지은 그대로를 첫 commit으로 남긴다(Git 사용자 이름·이메일이 설정돼 있을 때만, 로컬에만). push는 하지 않는다.
  첫 commit이 있어야 `update`가 엔진 변경을 비교할 수 있다.
- 설계도는 그대로 둔다.
"""
from __future__ import annotations

import json
import shutil
import subprocess
from datetime import datetime, timezone
from pathlib import Path

from . import registry

SKIP = shutil.ignore_patterns('.git', '__pycache__', '*.pyc', '*.tmp', '.lock')


def _origin(source):
    try:
        result = subprocess.run(['git', 'remote', 'get-url', 'origin'], cwd=source, capture_output=True, text=True)
    except OSError:
        return None
    return result.stdout.strip() or None


def _copy_outputs_skeleton(source, target, departments):
    """outputs는 빈 폴더(.gitkeep)만 옮긴다. 설계도에서 시험한 카드·기록은 새 연구단지의 것이 아니다."""
    for dept in departments:
        out = target / dept / 'outputs'
        if out.exists():
            shutil.rmtree(out)
        out.mkdir(parents=True)
        (out / '.gitkeep').write_text('')


def build(path, name=None, source=None):
    source = Path(source or registry.root()).resolve()
    raw = Path(path).expanduser()
    if not raw.is_absolute():
        raise ValueError('경로는 절대 경로로 주세요(예: /home/<사용자>/Workspace/MyCampus). 연구자에게 확인한 경로여야 합니다')
    target = raw.resolve()
    if target == source or source in target.parents:
        raise ValueError('설계도 폴더 안에는 지을 수 없습니다. 설계도 밖의 경로를 고르세요')
    if target.exists() and any(target.iterdir()):
        raise ValueError(f'{target}에 이미 파일이 있습니다. 비어 있는 새 경로를 고르세요(덮어쓰지 않습니다)')
    data = registry.load(source)
    if not target.parent.is_dir():
        raise ValueError(f'상위 폴더 {target.parent}가 없습니다. 연구자에게 경로를 다시 확인하세요')
    if target.exists():
        target.rmdir()
    shutil.copytree(source, target, ignore=SKIP, copy_function=shutil.copy2)
    _copy_outputs_skeleton(source, target, registry.departments(data))
    version = (source / 'researchcraft' / 'VERSION').read_text(encoding='utf-8').strip()
    upstream = _origin(source)
    data['status'] = 'built'
    data['built'] = {'at': datetime.now(timezone.utc).astimezone().isoformat(timespec='seconds'),
                     'engine_version': version, 'upstream': upstream}
    if name:
        data['campus_name'] = name
    registry.save(data, target)
    git = shutil.which('git')
    committed = False
    if git:
        subprocess.run([git, 'init', '-q'], cwd=target, check=False)
        if upstream:
            subprocess.run([git, 'remote', 'add', 'upstream', upstream], cwd=target, check=False)
        email = subprocess.run([git, 'config', 'user.email'], cwd=target, capture_output=True, text=True).stdout.strip()
        if email:
            subprocess.run([git, 'add', '-A'], cwd=target, check=False)
            message = f"연구단지 건설: {data['campus_name']} (ResearchCraft {version})"
            result = subprocess.run([git, 'commit', '-q', '-m', message], cwd=target, capture_output=True, text=True)
            committed = result.returncode == 0
    return target, upstream, committed

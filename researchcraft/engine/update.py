"""엔진 업데이트: ResearchCraft 원본 저장소의 정해진 판에서 엔진 파일만 받아 온다.

엔진 = UPSTREAM_PATHS. 부처 폴더·campus.json·연구 내용은 건드리지 않는다.
받은 뒤 commit은 사람이 한다(자동 commit·push 없음).

    git remote add upstream <ResearchCraft 저장소 주소>     # 처음 한 번
    python researchcraft/campus.py update --ref v0.2.0        # 판 지정(권장)
    python researchcraft/campus.py update --ref upstream/main --dry-run
"""
from __future__ import annotations

import subprocess

from . import registry

UPSTREAM_PATHS = ('researchcraft', '.vscode', 'AGENTS.md', 'CLAUDE.md', 'README.md', 'NOTICE', 'CITATION.cff', '.gitignore')


def git(*args, check=True):
    result = subprocess.run(('git',) + args, cwd=registry.root(), capture_output=True, text=True)
    if check and result.returncode:
        raise RuntimeError(f"git {' '.join(args)} 실패: {result.stderr.strip()}")
    return result.stdout


def current_version():
    return (registry.root() / 'researchcraft' / 'VERSION').read_text(encoding='utf-8').strip()


def update(ref, remote='upstream', dry_run=False):
    if git('rev-parse', '--verify', '-q', 'HEAD', check=False).strip() == '':
        raise RuntimeError('아직 commit이 없습니다. 엔진 업데이트는 마지막 commit과 비교합니다. '
                           '먼저 지금 상태를 commit하세요: git add -A && git commit -m "연구단지 건설"')
    if remote:
        git('fetch', '--tags', remote)
    dirty = git('status', '--porcelain', '--', *UPSTREAM_PATHS).strip()
    if dirty:
        raise RuntimeError('엔진 파일에 commit하지 않은 변경이 있습니다. 엔진은 고치지 않는 것이 원칙입니다. '
                           '바꾸려면 원본 저장소에 제안하세요:\n' + dirty)
    target = git('show', f'{ref}:researchcraft/VERSION').strip()
    changes = git('diff', '--name-status', 'HEAD', ref, '--', *UPSTREAM_PATHS).strip()
    print(f'엔진 판 {current_version()} → {target} ({ref})')
    print(changes or '바뀐 엔진 파일이 없습니다.')
    if dry_run or not changes:
        return
    for line in changes.splitlines():
        status, *paths = line.split('\t')
        if status.startswith('D'):
            git('rm', '-q', '--', paths[0])
        elif status.startswith('R'):
            git('rm', '-q', '--', paths[0])
            git('checkout', ref, '--', paths[1])
        else:
            git('checkout', ref, '--', paths[-1])
    print('받았습니다. researchcraft/docs/log_releases.md에서 바뀐 점을 읽고, '
          '`python researchcraft/campus.py selftest`와 `check`를 돌린 뒤 commit하세요.')

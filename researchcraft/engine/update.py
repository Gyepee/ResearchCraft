"""엔진 업데이트: ResearchCraft 원본 저장소의 정해진 판에서 엔진 파일만 받아 온다.

엔진 = researchcraft/ENGINE_PATHS에 적힌 경로. 지금 판과 받을 판의 목록을 합쳐 쓰므로, 새 판에서 엔진 파일이
늘어도 한 번에 받는다. 부처 폴더·campus.json·연구 내용은 건드리지 않는다.
이 연구단지에서 고쳐 commit한 엔진 파일은 덮어쓰지 않는다: 지금 판의 원본 태그(v<VERSION>)와 비교해, 고친 파일은
원본 변경과 3-way로 합치고, 합칠 수 없으면 그대로 두고 알린다.
받은 뒤 commit은 사람이 한다(자동 commit·push 없음).

    git remote add upstream <ResearchCraft 저장소 주소>     # 처음 한 번
    python researchcraft/campus.py update --ref v0.2.0        # 판 지정(권장)
    python researchcraft/campus.py update --ref upstream/main --dry-run
"""
from __future__ import annotations

import subprocess

from . import registry

UPSTREAM_PATHS = ('researchcraft', '.vscode', 'AGENTS.md', 'CLAUDE.md', 'README.md', 'NOTICE', 'CITATION.cff', '.gitignore')
LIST_FILE = 'researchcraft/ENGINE_PATHS'


def _parse(text):
    return [line.strip() for line in text.splitlines() if line.strip() and not line.startswith('#')]


def engine_paths(ref=None):
    """지금 판의 엔진 경로 + (ref가 있으면) 받을 판의 엔진 경로."""
    local = registry.root() / LIST_FILE
    paths = list(_parse(local.read_text(encoding='utf-8')) if local.is_file() else UPSTREAM_PATHS)
    if ref:
        remote_list = git('show', f'{ref}:{LIST_FILE}', check=False)
        for path in _parse(remote_list):
            if path not in paths:
                paths.append(path)
    return tuple(paths)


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
    paths = engine_paths(ref)
    dirty = git('status', '--porcelain', '--', *paths).strip()
    if dirty:
        raise RuntimeError('엔진 파일에 commit하지 않은 변경이 있습니다. 고친 것이라면 먼저 이유를 적어 commit하세요. '
                           'update는 commit된 변경을 원본 새 판과 합칩니다:\n' + dirty)
    now = current_version()
    target = git('show', f'{ref}:researchcraft/VERSION').strip()
    base = f'v{now}'
    if not git('rev-parse', '--verify', '-q', base + '^{commit}', check=False).strip():
        raise RuntimeError(f'지금 판의 원본 태그 {base}를 찾지 못했습니다. 이 연구단지에서 고친 엔진 파일과 원본 변경을 '
                           f'구분할 수 없어 멈춥니다. git fetch --tags {remote or "upstream"} 뒤 다시 시도하세요.')
    changes = git('diff', '--no-renames', '--name-status', 'HEAD', ref, '--', *paths).strip()
    print(f'엔진 판 {now} → {target} ({ref})')
    if not changes:
        print('바뀐 엔진 파일이 없습니다.')
        return
    plan = []
    for line in changes.splitlines():
        status, path = line.split('\t', 1)
        local, original = blob('HEAD', path), blob(base, path)
        if status == 'A' or local == original:
            plan.append((status, path, 'take'))           # 이 연구단지에서 고치지 않은 파일: 원본 새 판을 받는다
        elif status == 'D':
            plan.append((status, path, 'keep'))           # 원본은 지웠지만 여기서 고친 파일: 남긴다
        elif merge_file(path, base, ref, write=False):
            plan.append((status, path, 'merge'))          # 여기서 고친 파일: 원본 변경과 합친다
        else:
            plan.append((status, path, 'conflict'))       # 합칠 수 없음: 그대로 두고 알린다
    label = {'take': '받음', 'keep': '여기서 고친 파일이라 남김(원본에서는 지움)',
             'merge': '여기서 고친 파일 · 원본 변경과 합침', 'conflict': '여기서 고친 파일 · 충돌, 그대로 두고 직접 합침'}
    for status, path, how in plan:
        print(f'{status}\t{path}' + ('' if how == 'take' else f'  ← {label[how]}'))
    if dry_run:
        return
    merged, conflicts, kept = [], [], []
    for status, path, how in plan:
        if how == 'take':
            if status == 'D':
                git('rm', '-q', '--', path)
            else:
                git('checkout', ref, '--', path)
        elif how == 'keep':
            kept.append(path)
        elif how == 'merge' and merge_file(path, base, ref):
            git('add', '--', path)
            merged.append(path)
        else:
            conflicts.append(path)
    if merged:
        print('여기서 고친 내용과 원본 변경을 합침: ' + ', '.join(merged) + ' — 합친 결과를 확인하세요.')
    if kept:
        print('원본에서 지웠지만 여기서 고친 파일이라 남겨 둠: ' + ', '.join(kept))
    if conflicts:
        print('자동으로 합치지 못해 그대로 둔 파일(직접 합치세요):')
        for path in conflicts:
            print(f'  {path}   비교: git diff {base} {ref} -- {path}')
    print('받았습니다. researchcraft/docs/log_releases.md에서 바뀐 점을 읽고, '
          '`python researchcraft/campus.py selftest`와 `check`를 돌린 뒤 commit하세요.')


def blob(ref, path):
    """그 판의 파일 내용(바이트). 없으면 None."""
    result = subprocess.run(['git', 'show', f'{ref}:{path}'], cwd=registry.root(), capture_output=True)
    return result.stdout if result.returncode == 0 else None


def merge_file(path, base, ref, write=True):
    """3-way 합치기(여기 HEAD · 원본 이전 판 · 원본 새 판). 충돌 없이 합쳐질 때만 파일을 쓴다."""
    import tempfile
    from pathlib import Path
    parts = [blob('HEAD', path), blob(base, path) or b'', blob(ref, path)]
    if parts[0] is None or parts[2] is None or any(b'\0' in p for p in parts):
        return False                                       # 그림 같은 이진 파일은 사람이 고른다
    with tempfile.TemporaryDirectory() as tmp:
        names = []
        for name, content in zip(('local', 'base', 'new'), parts):
            p = Path(tmp) / name
            p.write_bytes(content)
            names.append(str(p))
        result = subprocess.run(['git', 'merge-file', '-p', *names], capture_output=True)
    if result.returncode != 0:
        return False
    if write:
        (registry.root() / path).write_bytes(result.stdout)
    return True


def engine_changes():
    """이 연구단지에서 원본과 다르게 고친 엔진 파일과 그 commit을 보여 준다(읽기만).

    공동 연구자가 무엇을 바꿨는지 원본 관리자가 추적할 때, 또는 원본 저장소에 알릴 변경을 고를 때 쓴다.
    """
    now = current_version()
    base = f'v{now}'
    paths = engine_paths()
    lines = [f'# 기록: 원본 ResearchCraft {base}와 다른 엔진 파일', '']
    if 'upstream' in git('remote', check=False).split():
        git('fetch', '-q', '--tags', 'upstream', check=False)   # 비교 기준 태그만 받는다(이 연구단지의 파일은 바꾸지 않음)
    if not git('rev-parse', '--verify', '-q', base + '^{commit}', check=False).strip():
        return (f'원본 태그 {base}가 없습니다. git fetch --tags upstream 뒤 다시 돌리세요.', 1)
    diff = git('diff', '--no-renames', '--name-status', base, 'HEAD', '--', *paths).strip()
    dirty = git('status', '--porcelain', '--', *paths).strip()
    if not diff and not dirty:
        lines.append(f'원본 {base}와 같습니다. 고친 엔진 파일이 없습니다.')
        return ('\n'.join(lines), 0)
    if diff:
        from .checks import MARK
        unmarked = []
        for entry in diff.splitlines():
            status, path = entry.split('\t', 1)
            if status == 'D':
                continue
            added = [l for l in git('diff', base, 'HEAD', '--', path).splitlines()
                     if l.startswith('+') and not l.startswith('+++')]
            if not any(MARK.search(l) for l in added):
                unmarked.append(path)
        lines += ['## 고쳐 commit한 파일(원본과 비교)', '', '```', diff, '```', '']
        if unmarked:
            lines += ['## 「연구단지 수정」 표시 없이 고친 파일', '',
                      '고친 자리에 `[연구단지 수정 YYYY-MM-DD] 이유` 표시를 더하세요'
                      '(researchcraft/docs/rules_origin_and_local_changes.md).', '']
            lines += [f'- {p}' for p in unmarked] + ['']
        lines += [
                  '## 그 파일들을 바꾼 commit(건설 commit 이후)', '', '```']
        changed = [line.split('\t', 1)[1] for line in diff.splitlines()]
        root_commit = git('rev-list', '--max-parents=0', 'HEAD').split()
        log = git('log', '--date=short', '--format=%h %ad %an · %s', 'HEAD', '--', *changed).strip().splitlines()
        lines += [l for l in log if l.split()[0] not in {c[:len(l.split()[0])] for c in root_commit}] or ['(건설 commit 뿐)']
        lines += ['```', '', f'자세히: git diff {base} HEAD -- <파일>']
    if dirty:
        lines += ['', '## 아직 commit하지 않은 엔진 변경', '', '```', dirty, '```']
    return ('\n'.join(lines), 0)

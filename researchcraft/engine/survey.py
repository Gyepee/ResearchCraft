"""자료 형식 검토: 카드를 설계하기 전에 자료가 어떤 모양인지 읽기만 해서 요약한다.

자료나 DB 형식을 모르는 사람도 「무엇이 몇 개, 어떤 열·키·표로 되어 있는지」를 보고
카드의 대상(subject_id)·항목(item_id)·요약 숫자를 고를 수 있게 한다. 아무것도 고치지 않는다.

    python researchcraft/campus.py survey-data <폴더 또는 파일> [--output <부처>/docs/facts_<자료>_format.md]
"""
from __future__ import annotations

import csv
import json
import sqlite3
from collections import Counter, defaultdict
from datetime import date
from pathlib import Path

MAX_FILES = 200000
SAMPLES = 3
SPECIAL = {
    '.parquet': 'Parquet 표(pyarrow·pandas 필요)', '.feather': 'Feather 표(pyarrow 필요)',
    '.h5': 'HDF5(h5py 필요)', '.hdf5': 'HDF5(h5py 필요)', '.nwb': 'NWB(pynwb 필요)',
    '.mat': 'MATLAB(scipy·h5py 필요)', '.npy': 'NumPy 배열(numpy 필요)', '.npz': 'NumPy 묶음(numpy 필요)',
    '.xlsx': 'Excel(openpyxl 필요)', '.xls': 'Excel(xlrd 필요)', '.tif': 'TIFF 영상', '.tiff': 'TIFF 영상',
    '.avi': '영상', '.mp4': '영상', '.png': '그림', '.jpg': '그림', '.pdf': '문서',
    '.pkl': 'Python pickle(신뢰할 수 있는 자료만 열 것)', '.pickle': 'Python pickle(신뢰할 수 있는 자료만 열 것)',
}
DB_HINTS = ('dj_local_conf.json', '.my.cnf', 'database.yml', 'database.yaml', '.env')


def size(n):
    for unit in ('B', 'KB', 'MB', 'GB', 'TB'):
        if n < 1024 or unit == 'TB':
            return f'{n:.0f} {unit}' if unit == 'B' else f'{n:.1f} {unit}'
        n /= 1024


def csv_summary(path):
    with open(path, encoding='utf-8-sig', errors='replace', newline='') as handle:
        dialect = csv.excel_tab if path.suffix == '.tsv' else csv.excel
        reader = csv.reader(handle, dialect)
        header = next(reader, [])
        rows = 0
        first = None
        for row in reader:
            rows += 1
            if first is None:
                first = row
            if rows >= 100000:
                break
    lines = [f'열 {len(header)}개: ' + ', '.join(f'`{h}`' for h in header[:30]) + (' …' if len(header) > 30 else ''),
             f"행 {rows:,}개{' 이상' if rows >= 100000 else ''}"]
    if first:
        lines.append('첫 행: ' + ', '.join(f'{h}={v}' for h, v in list(zip(header, first))[:12]))
    return lines


def json_shape(value, depth=0):
    if depth > 2:
        return '…'
    if isinstance(value, dict):
        keys = list(value)[:15]
        return '{' + ', '.join(f'{k}: {json_shape(value[k], depth + 1)}' for k in keys) + (', …' if len(value) > 15 else '') + '}'
    if isinstance(value, list):
        return f'[{len(value)}개 × ' + (json_shape(value[0], depth + 1) if value else '비어 있음') + ']'
    return type(value).__name__


def json_summary(path):
    if path.stat().st_size > 20 * 1024 * 1024:
        return ['20 MB가 넘어 구조를 읽지 않았습니다']
    try:
        return ['구조: ' + json_shape(json.loads(path.read_text(encoding='utf-8-sig')))]
    except ValueError as exc:
        return [f'JSON으로 읽지 못함: {exc}']


def sqlite_summary(path):
    lines = []
    with sqlite3.connect(f'file:{path}?mode=ro', uri=True) as db:
        tables = [r[0] for r in db.execute("SELECT name FROM sqlite_master WHERE type='table' ORDER BY name")]
        lines.append(f'표 {len(tables)}개')
        for table in tables[:40]:
            columns = [f'`{c[1]}` {c[2]}' for c in db.execute(f'PRAGMA table_info("{table}")')]
            count = db.execute(f'SELECT COUNT(*) FROM "{table}"').fetchone()[0]
            lines.append(f'`{table}` · 행 {count:,} · ' + ', '.join(columns[:20]))
    return lines


def is_sqlite(path):
    try:
        with open(path, 'rb') as handle:
            return handle.read(16) == b'SQLite format 3\x00'
    except OSError:
        return False


def survey(target):
    target = Path(target).resolve()
    files = [target] if target.is_file() else []
    if target.is_dir():
        for path in target.rglob('*'):
            if path.is_file() and not path.is_symlink() and not any(p.startswith('.') for p in path.relative_to(target).parts):
                files.append(path)
                if len(files) >= MAX_FILES:
                    break
    by_ext, bytes_by_ext, examples = Counter(), Counter(), defaultdict(list)
    folders = Counter()
    for path in files:
        ext = path.suffix.lower() or '(확장자 없음)'
        by_ext[ext] += 1
        bytes_by_ext[ext] += path.stat().st_size
        if len(examples[ext]) < SAMPLES:
            examples[ext].append(path)
        if target.is_dir():
            rel = path.relative_to(target)
            folders[rel.parts[0] if len(rel.parts) > 1 else '(최상위)'] += 1
    out = [f'# 사실: {target.name} 자료 형식', '',
           f'{date.today().isoformat()} `campus.py survey-data`로 읽기만 해서 만든 요약이다. 자료를 고치지 않았다. '
           '내용의 의미(무엇이 대상·조건인지)는 이 요약으로 확정하지 않고 연구자에게 확인한다.', '',
           f'- 위치: `{target}`',
           f"- 파일 {len(files):,}개{' (상한에서 멈춤)' if len(files) >= MAX_FILES else ''} · {size(sum(bytes_by_ext.values()))}", '']
    if folders:
        out += ['## 하위 폴더', '', '| 폴더 | 파일 수 |', '|---|---|']
        out += [f'| `{k}` | {v:,} |' for k, v in folders.most_common(20)]
        out.append('')
    out += ['## 파일 종류', '', '| 확장자 | 파일 수 | 용량 | 예시 | 형식 |', '|---|---|---|---|---|']
    for ext, n in by_ext.most_common():
        sample = examples[ext][0]
        shown = sample.relative_to(target) if target.is_dir() else sample.name
        note = 'SQLite DB' if is_sqlite(sample) else SPECIAL.get(ext, '')
        out.append(f'| `{ext}` | {n:,} | {size(bytes_by_ext[ext])} | `{shown}` | {note} |')
    out.append('')
    detail = []
    for ext, paths in examples.items():
        for path in paths[:2]:
            shown = path.relative_to(target) if target.is_dir() else path.name
            try:
                if is_sqlite(path):
                    lines = sqlite_summary(path)
                elif ext in ('.csv', '.tsv'):
                    lines = csv_summary(path)
                elif ext == '.json':
                    lines = json_summary(path)
                else:
                    continue
            except (OSError, sqlite3.Error, csv.Error) as exc:
                lines = [f'읽지 못함: {exc}']
            detail += [f'### `{shown}`', ''] + [f'- {line}' for line in lines] + ['']
    if detail:
        out += ['## 표·구조 예시', ''] + detail
    hints = [p for p in files if p.name in DB_HINTS]
    out += ['## 다음에 확인할 것', '',
            '- 카드 한 장이 가리킬 대상(`subject_id`)과 항목(`item_id`)은 위의 어느 폴더·열·키인가?',
            '- 사람이 판단해야 하는 조건은 무엇인가? 어느 값이 기준을 벗어나면 「검토 필요」인가?',
            '- 카드 머리 아래 숫자 세 개(`summary`)와 대표 그림 한 장은 무엇으로 할까?']
    if hints:
        out.append('- DB 접속 설정으로 보이는 파일이 있다(' + ', '.join(f'`{p.name}`' for p in hints[:5]) +
                   '). 내용(비밀번호)을 출력하지 않았다. 서버 DB라면 표 구조를 관리자에게 받거나 읽기 전용 계정으로 조회한다.')
    if any(ext in SPECIAL for ext in by_ext):
        out.append('- 표에 「필요」로 적힌 형식은 표준 라이브러리로 열지 않았다. 해당 부처 환경에서 구조를 확인해 이 문서 끝에 덧붙인다.')
    return '\n'.join(out) + '\n'

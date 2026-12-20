"""규약 점검: 부처 폴더 구조·파일 이름·md 제목·온톨로지. 고치지 않고 발견만 보고한다.

규칙 원본: researchcraft/docs/rules_file_naming.md, rules_campus_structure.md, guide_ontology.md
"""
from __future__ import annotations

import csv
import re
from pathlib import Path

from . import registry

TOP_LEVEL = {'README.md', 'AGENTS.md', 'CLAUDE.md', 'docs', 'scripts', 'src', 'outputs', '.gitignore'}
MD_KINDS = {'rules': '규칙', 'facts': '사실', 'guide': '안내', 'contract': '계약', 'questions': '질문', 'log': '기록'}
MD_NAME = re.compile(r'^(rules|facts|guide|contract|questions|log)_[a-z0-9]+(_[a-z0-9]+)*\.md$')
FILE_NAME = re.compile(r'^[a-z0-9]+([_-][a-z0-9]+)*(\.[a-z0-9]+)+$')
SNAKE = re.compile(r'^[a-z][a-z0-9]*(_[a-z0-9]+)*$')
SCRIPT = re.compile(r'^[a-z][a-z0-9]*(_[a-z0-9]+)+\.(py|sh|r|m|jl)$')
VAGUE = {'test', 'tmp', 'temp', 'new', 'final', 'untitled', 'copy', 'data', 'file', 'script', 'output',
         'result', 'results', 'misc', 'stuff', 'foo', 'bar', 'run', 'main', 'old', 'backup', 'draft'}
VAGUE_TAIL = re.compile(r'(^|[_-])(final|copy|new|old|tmp|temp|backup)\d*$')
SKIP_DIRS = {'.git', '__pycache__', 'node_modules', '.ipynb_checkpoints'}
KNOWN_NAMES = {'README.md', 'AGENTS.md', 'CLAUDE.md', '__init__.py', '.gitkeep', '.gitignore', '.lock'}
ONTOLOGY_COLUMNS = ['term_id', 'label_ko', 'definition', 'synonyms', 'distinct_from', 'scope', 'status',
                    'decided_on', 'source']
TERM_ID = re.compile(r'^[a-z][a-z0-9]*(_[a-z0-9]+)*$')
TERM_STATUS = {'proposed', 'accepted', 'deprecated'}


def finding(department, level, path, rule, message):
    return {'department': department, 'level': level, 'path': path, 'rule': rule, 'message': message}


def _stem_is_vague(name):
    stem = name.split('.')[0]
    return stem in VAGUE or VAGUE_TAIL.search(stem) is not None or stem.isdigit()


def check_department(root, dept):
    base = Path(root) / dept
    out = []
    for child in sorted(base.iterdir()):
        if child.name not in TOP_LEVEL and not child.name.startswith('.'):
            out.append(finding(dept, 'warning', f'{dept}/{child.name}', 'structure',
                               '부처 최상위에는 README·AGENTS·docs·scripts·src·outputs만 둡니다'))
    for name in ('README.md', 'AGENTS.md'):
        if not (base / name).is_file():
            out.append(finding(dept, 'error', f'{dept}/{name}', 'structure', f'{name}가 없습니다'))
    readme = base / 'README.md'
    if readme.is_file():
        text = readme.read_text(encoding='utf-8', errors='replace')
        if '## 왜 이 부처를 두는가' not in text:
            out.append(finding(dept, 'warning', f'{dept}/README.md', 'purpose', 'README에 「## 왜 이 부처를 두는가」 절이 없습니다'))
        elif '(연구자가 채운다' in text:
            out.append(finding(dept, 'warning', f'{dept}/README.md', 'purpose', '「왜 이 부처를 두는가」를 채우세요'))
    for path in sorted(base.rglob('*')):
        rel = path.relative_to(root).as_posix()
        parts = path.relative_to(base).parts
        if any(p in SKIP_DIRS for p in parts) or path.is_symlink():
            continue
        if parts[0] == 'outputs':
            # 산출물은 도구 폴더 이름만 본다. 안쪽 이름은 각 도구의 계약을 따른다.
            if len(parts) == 2 and path.is_dir() and not SNAKE.match(path.name):
                out.append(finding(dept, 'warning', rel, 'naming', '`outputs/<도구>/`는 소문자·밑줄 이름입니다'))
            continue
        name = path.name
        if path.is_dir():
            if not SNAKE.match(name):
                out.append(finding(dept, 'warning', rel, 'naming', '폴더 이름은 소문자·밑줄로 내용을 드러냅니다'))
            elif name in VAGUE:
                out.append(finding(dept, 'warning', rel, 'naming', f'`{name}`는 내용을 알 수 없는 이름입니다'))
            continue
        if name in KNOWN_NAMES:
            continue
        if path.suffix == '.md':
            if not MD_NAME.match(name):
                out.append(finding(dept, 'error', rel, 'naming',
                                   'md 이름은 `<종류>_<주제>.md`(rules·facts·guide·contract·questions·log)입니다'))
            else:
                kind = name.split('_', 1)[0]
                first = path.read_text(encoding='utf-8', errors='replace').lstrip().splitlines()[:1]
                if not first or not first[0].startswith(f'# {MD_KINDS[kind]}: '):
                    out.append(finding(dept, 'warning', rel, 'heading', f'첫 제목은 `# {MD_KINDS[kind]}: <주제>`입니다'))
            continue
        if not FILE_NAME.match(name):
            out.append(finding(dept, 'warning', rel, 'naming', '파일 이름은 소문자·숫자·밑줄(또는 하이픈)입니다'))
        elif _stem_is_vague(name):
            out.append(finding(dept, 'warning', rel, 'naming', f'`{name}`는 내용을 알 수 없는 이름입니다'))
        elif parts[0] == 'scripts' and not SCRIPT.match(name):
            out.append(finding(dept, 'warning', rel, 'naming', '실행 진입점은 `<동사>_<대상>.py`처럼 두 단어 이상입니다'))
    return out


def read_terms(path):
    with open(path, encoding='utf-8', newline='') as handle:
        reader = csv.DictReader(handle)
        return reader.fieldnames or [], list(reader)


def check_ontology(root, data):
    central = registry.central(data)
    out = []
    main = Path(root) / central / 'docs' / 'ontology_terms.csv'
    if not main.is_file():
        return [finding(central, 'error', main.relative_to(root).as_posix(), 'ontology', '메인 온톨로지가 없습니다')]
    columns, terms = read_terms(main)
    if columns != ONTOLOGY_COLUMNS:
        out.append(finding(central, 'error', 'ontology', 'ontology', '열 순서: ' + ','.join(ONTOLOGY_COLUMNS)))
    ids, words = {}, {}
    for row in terms:
        tid = row.get('term_id', '')
        if not TERM_ID.match(tid):
            out.append(finding(central, 'error', main.name, 'ontology', f'term_id `{tid}`: 소문자·밑줄'))
        if tid in ids:
            out.append(finding(central, 'error', main.name, 'ontology', f'term_id `{tid}` 중복'))
        if row.get('status') not in TERM_STATUS:
            out.append(finding(central, 'error', main.name, 'ontology', f'`{tid}` status: proposed·accepted·deprecated'))
        ids[tid] = central
        for word in [row.get('label_ko', '')] + [w for w in (row.get('synonyms') or '').split('|') if w]:
            word = word.strip()
            if word in words and words[word] != tid:
                out.append(finding(central, 'warning', main.name, 'ontology',
                                   f'`{word}`가 `{words[word]}`와 `{tid}` 두 용어에 걸립니다. distinct_from으로 구분하세요'))
            words[word] = tid
    for dept in registry.departments(data):
        local = Path(root) / dept / 'docs' / 'ontology_terms_local.csv'
        if dept == central or not local.is_file():
            continue
        columns, rows = read_terms(local)
        if columns != ONTOLOGY_COLUMNS + ['extends']:
            out.append(finding(dept, 'error', local.name, 'ontology', '부처 온톨로지 열: 메인 열 + extends'))
        for row in rows:
            tid = row.get('term_id', '')
            if tid in ids:
                out.append(finding(dept, 'error', local.name, 'ontology',
                                   f'`{tid}`는 {ids[tid]}에 이미 있습니다. 부처에서 다시 정의하지 않습니다'))
            if row.get('extends') and row['extends'] not in ids:
                out.append(finding(dept, 'warning', local.name, 'ontology', f"extends `{row['extends']}`가 메인에 없습니다"))
            for word in [row.get('label_ko', '')] + [w for w in (row.get('synonyms') or '').split('|') if w]:
                if word.strip() in words:
                    out.append(finding(dept, 'warning', local.name, 'ontology',
                                       f'`{word.strip()}`는 메인 용어 `{words[word.strip()]}`와 겹칩니다. 중앙 부처와 정리하세요'))
            ids[tid] = dept
    return out


def check_all(root=None, data=None):
    root = Path(root or registry.root())
    data = data or registry.load(root)
    out = registry.validate(data, root)
    for dept in registry.departments(data):
        out += check_department(root, dept)
    out += check_ontology(root, data)
    from . import campus_map
    if not [f for f in out if f['rule'] == 'registry' and f['level'] == 'error']:
        out += campus_map.check(root)
    return out


# 원본 규약과 이 연구단지의 수정 구분(researchcraft/docs/rules_origin_and_local_changes.md)
MARK = re.compile(r'\[연구단지 수정 \d{4}-\d{2}-\d{2}\]')
MARK_SUFFIXES = {'.md', '.py', '.sh', '.js', '.css', '.html', '.json', '.txt', '.cff'}


def origin_paths(root):
    """원본 규약이 있는 경로: researchcraft/ENGINE_PATHS의 경로 + 각 부처의 AGENTS.md(원본에서 온 틀)."""
    root = Path(root)
    listed = root / 'researchcraft' / 'ENGINE_PATHS'
    names = [l.strip() for l in listed.read_text(encoding='utf-8').splitlines()
             if l.strip() and not l.startswith('#')] if listed.is_file() else ['researchcraft', 'AGENTS.md']
    files = []
    for name in names:
        path = root / name
        if path.is_dir():
            files += [p for p in sorted(path.rglob('*')) if p.is_file() and p.suffix in MARK_SUFFIXES
                      and not any(part in SKIP_DIRS for part in p.parts)]
        elif path.is_file():
            files.append(path)
    for dept in registry.departments(registry.load(root)):
        if (root / dept / 'AGENTS.md').is_file():
            files.append(root / dept / 'AGENTS.md')
    return files


def local_marks(root=None):
    """원본 규약 안의 「연구단지 수정」 표시: [(경로, 개수)]. git 없이 파일만 읽는다."""
    root = Path(root or registry.root())
    out = []
    for path in origin_paths(root):
        count = len(MARK.findall(path.read_text(encoding='utf-8', errors='replace')))
        if count:
            out.append((path.relative_to(root).as_posix(), count))
    return out

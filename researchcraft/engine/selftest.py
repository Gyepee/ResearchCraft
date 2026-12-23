"""임시 연구단지에서 핵심 흐름을 시험한다(실제 저장소는 건드리지 않음).

카드 쓰기 → 같은 내용이면 판 유지 → 판단 저장 → 처리 대기 → 처리 기록 → 카드 다시 쓰기 시 이전 판 처리
→ 관측 추이·문서 변경 → 새 부처 등록 → 규약 점검.
"""
from __future__ import annotations

import json
import os
import shutil
import tempfile
import time
from pathlib import Path

from . import cards, checks, observe, registry, reviews, server, templates


def run():
    source = registry.root()
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp) / 'campus'
        shutil.copytree(source, root, ignore=shutil.ignore_patterns('.git', 'outputs', '__pycache__'))
        data = registry.load(root)  # 지은 연구단지에서 돌려도 설계도 상태로 시험한다
        data['status'] = 'blueprint'
        data.pop('built', None)
        registry.save(data, root)
        old = os.environ.get('CAMPUS_ROOT')
        os.environ['CAMPUS_ROOT'] = str(root)
        try:
            _run(root)
        finally:
            if old is None:
                os.environ.pop('CAMPUS_ROOT')
            else:
                os.environ['CAMPUS_ROOT'] = old
    print('selftest 통과')
    return 0


def _station(root, central, owner):
    """우주정거장 스킨: 건물 배정, 보고서 경로 제한, 우선순위 기록."""
    from . import station
    original = registry.load(root)
    first = station.brief(root)
    assert first['places']['headquarters'] == central and first['places']['server'] == owner
    assert first['slurm'] is None and first['questions'] is None and first['reports'] == []
    report = f'{central}/docs/log_handoffs.md'
    registry.save(dict(original, skin='abyss_station', station={
        'name': '시험 기지', 'places': {'dome': 'SignalAnalysis'},
        'reports': [{'id': '001', 'title': '보고서', 'department': central, 'path': report},
                    {'id': '002', 'title': '밖', 'department': central, 'path': '../secret.md'}]}), root)
    questions = root / central / 'docs' / 'questions_station.tsv'
    questions.write_text('id\tlink\tpriority\tko\ten\tvoice\talternative\nQ1\tH000\thigh\t질문\tQ\t-\t다른 설명\n', encoding='utf-8')
    out = station.brief(root)
    assert out['name'] == '시험 기지' and out['places']['dome'] == 'SignalAnalysis'
    assert out['reports'][0]['body'] and out['reports'][1]['body'] is None
    assert station.priorities(root, {'id': 'Q1', 'priority': 'low', 'previous': None}) == {'Q1': 'low'}
    for bad in ({'id': 'Q1', 'priority': 'high', 'previous': None}, {'id': 'Q9', 'priority': 'low'}):
        try:
            station.priorities(root, bad)
            raise AssertionError('잘못된 우선순위가 저장됨')
        except ValueError:
            pass
    questions.unlink()
    (root / central / 'outputs' / 'question_priorities.tsv').unlink()
    registry.save(original, root)


def _lagoon(root, owner):
    """석호 스킨: 화면 조립, 배치 저장, 잘못된 배치 거절."""
    from . import lagoon, server
    text = lagoon.page(server.STATIC)
    assert '/static/lagoon/theme.css' in text and '/static/lagoon/bridge.js' in text and '/classic' in text
    assert lagoon.load(root) is None
    good = {'buildings': {owner: {'x': 10, 'y': 57, 'w': 8, 'look': 'control_tower'}}, 'decor': [['yacht', 55, 62, 8.5, 1]], 'plans': []}
    lagoon.save(root, dict(good, extra='버림'))
    assert lagoon.load(root) == good, lagoon.load(root)
    for bad in ({}, dict(good, buildings={'../x': good['buildings'][owner]}), dict(good, decor=[['yacht', 500, 1, 1]])):
        try:
            lagoon.save(root, bad)
            raise AssertionError('잘못된 배치가 저장됨')
        except ValueError:
            pass
    original = registry.load(root)
    assert not [p for p in registry.validate(dict(original, skin='lagoon'), root) if 'skin' in p['message']]
    lagoon.path(root).unlink()
    lagoon.path(root).parent.rmdir()


def _run(root):
    data = registry.load(root)
    owner = registry.dashboard_owner(data)
    central = registry.central(data)
    who = {'subject_id': 'S01', 'date': '2026-01-01', 'item_id': 'run1'}
    folder = cards.write_card(root, central, 'example_review', who, 'needs_review',
                              review={'issue': 'example_issue', 'reasons': ['시험 사유'], 'actions': ['hold']},
                              summary=[{'label': '값', 'value': 1, 'unit': ''}])
    assert folder.name == 'S01_2026-01-01_run1', folder.name
    first = cards.revision(folder / 'card.json')
    time.sleep(0.01)
    cards.write_card(root, central, 'example_review', who, 'needs_review',
                     review={'issue': 'example_issue', 'reasons': ['시험 사유'], 'actions': ['hold']},
                     summary=[{'label': '값', 'value': 1, 'unit': ''}])
    assert cards.revision(folder / 'card.json') == first, '같은 내용인데 판이 바뀜'

    def by_key():
        current, errors = cards.read_cards(root, registry.departments(registry.load(root)))
        assert not errors, errors
        return {c['key']: c for c in current}

    key = 'card:' + folder.relative_to(root).as_posix()
    card = by_key()[key]
    try:
        reviews.save_decision(root, owner, by_key(), [{'key': key, 'revision': 'old'}], 'comment', '메모')
        raise AssertionError('이전 판 저장이 막히지 않음')
    except ValueError:
        pass
    try:
        reviews.save_decision(root, owner, by_key(), [{'key': key, 'revision': card['revision']}], 'approve', '메모')
        raise AssertionError('허용하지 않는 판단이 저장됨')
    except ValueError:
        pass
    reviews.save_decision(root, owner, by_key(), [{'key': key, 'revision': card['revision']}], 'hold', '근거 확인 필요')
    states = {c['key']: c for c in server.state(root)['cards']}
    assert states[key]['state'] == 'handled', states[key]['state']
    reviews.resolve(root, owner, by_key(), [key], 'needs_user', '사용자 확인 필요')
    assert {c['key']: c for c in server.state(root)['cards']}[key]['state'] == 'handled'
    reviews.resolve(root, owner, by_key(), [key], 'resolved', '처리함')
    assert {c['key']: c for c in server.state(root)['cards']}[key]['state'] == 'resolved'
    time.sleep(0.01)
    cards.write_card(root, central, 'example_review', who, 'complete', summary=[{'label': '값', 'value': 2, 'unit': ''}])
    after = {c['key']: c for c in server.state(root)['cards']}[key]
    assert after['state'] == 'complete' and after['stale_decision'], after

    # 근거 파일이 카드보다 나중에 바뀌면 판단 저장을 막는다.
    table = root / central / 'docs' / 'research_hypotheses.csv'
    folder2 = cards.write_card(root, central, 'example_review', {'subject_id': 'S02', 'item_id': 'run1'}, 'needs_review',
                               review={'issue': 'example_issue', 'reasons': ['근거 시험']},
                               source=[table.relative_to(root).as_posix()])
    key2 = 'card:' + folder2.relative_to(root).as_posix()
    assert not by_key()[key2]['evidence_changed']
    time.sleep(0.01)
    table.write_text(table.read_text(encoding='utf-8') + '\n', encoding='utf-8')
    assert by_key()[key2]['evidence_changed']
    try:
        reviews.save_decision(root, owner, by_key(), [{'key': key2, 'revision': by_key()[key2]['revision']}], 'comment', '메모')
        raise AssertionError('근거가 바뀐 카드에 판단이 저장됨')
    except ValueError:
        pass

    first = observe.observe(root)
    assert first['document_changes'] == 0
    doc = root / central / 'docs' / 'log_handoffs.md'
    doc.write_text(doc.read_text(encoding='utf-8') + '\n추가\n', encoding='utf-8')
    second = observe.observe(root)
    assert second['document_changes'] == 1, second
    history = observe.read_history(root, owner)
    assert len(history) == 2 and central in history[-1]['departments']

    templates.new_department(root, 'SignalAnalysis', '신호 분석', '시험용 모듈',
                             purpose='시험 질문', split_reason='시험 이유', done_when='시험 끝')
    readme = (root / 'SignalAnalysis' / 'README.md').read_text(encoding='utf-8')
    assert '시험 질문' in readme and '(연구자가 채운다' not in readme
    assert 'SignalAnalysis' in registry.departments(registry.load(root))
    found = checks.check_department(root, 'SignalAnalysis')
    assert not [f for f in found if f['level'] == 'error'], found
    (root / 'SignalAnalysis' / 'docs' / 'notes.md').write_text('x')
    (root / 'SignalAnalysis' / 'scripts' / 'final2.py').write_text('')
    found = checks.check_department(root, 'SignalAnalysis')
    assert any('notes.md' in f['path'] for f in found) and any('final2.py' in f['path'] for f in found), found

    _station(root, central, owner)
    _lagoon(root, owner)

    assert server.state(root)['status'] == 'blueprint'
    from . import build
    target, _, committed = build.build(root.parent / 'built_campus', '시험 연구단지', source=root)
    if committed:
        import subprocess
        status = subprocess.run(['git', 'status', '--porcelain'], cwd=target, capture_output=True, text=True).stdout
        assert status == '', '첫 commit 뒤 남은 변경: ' + status
    built = registry.load(target)
    assert built['status'] == 'built' and built['campus_name'] == '시험 연구단지'
    assert 'path' not in built['built'], '호스트 고유 경로가 campus.json에 기록됨'
    from . import update
    listed = update._parse((root / update.LIST_FILE).read_text(encoding='utf-8'))
    assert tuple(listed) == update.UPSTREAM_PATHS, 'ENGINE_PATHS와 UPSTREAM_PATHS가 다름'
    assert (target / 'researchcraft' / 'campus.py').is_file() and (target / central / 'AGENTS.md').is_file()
    assert not any(p.is_dir() for p in (target / owner / 'outputs').iterdir()), '시험 산출물이 옮겨짐'
    try:
        build.build(target, source=root)
        raise AssertionError('빈 경로가 아닌데 지어짐')
    except ValueError:
        pass
    try:
        build.build('relative/path', source=root)
        raise AssertionError('상대 경로가 허용됨')
    except ValueError:
        pass

    for doc in sorted((root / 'researchcraft' / 'docs').glob('*.md')):
        third = doc.read_text(encoding='utf-8').split('\n')[2]
        assert third.startswith('> 원본: ResearchCraft'), f'{doc.name}에 원본 표시 줄이 없음'
    assert not checks.local_marks(root), '원본에 연구단지 수정 표시가 있음'
    agents = root / 'AGENTS.md'
    agents.write_text(agents.read_text(encoding='utf-8') + '\n> **[연구단지 수정 ' + '2026-01-02]** 이유: 시험\n', encoding='utf-8')
    assert checks.local_marks(root) == [('AGENTS.md', 1)], checks.local_marks(root)

    bad = dict(registry.load(root), map_theme='forest')
    assert any('map_theme' in p['message'] for p in registry.validate(bad, root)), '잘못된 배경 테마가 통과함'
    _map_cases(root)
    _build_step_cards(root, central)

    assert server.allowed_file(root, registry.departments(registry.load(root)), '../etc/passwd') is None
    assert server.allowed_file(root, [central], f'{central}/outputs/review_records/decisions.jsonl') is None
    json.dumps(server.state(root), ensure_ascii=False)


def _map_cases(root):
    """관계망 점검(campus_map): 확인 전 관계는 길이 없고, 흔한 실수는 오류·주의로 잡힌다."""
    from . import campus_map
    base = registry.load(root)
    depts = [dict(d) for d in base['departments']]
    a, b, c = depts[0]['folder'], depts[1]['folder'], depts[2]['folder']

    def problems(relations, departments=None):
        data = dict(base, departments=departments or depts, relations=relations)
        return campus_map.analyze(data)

    edges, found = problems([{'from': a, 'to': b, 'kind': 'flow'}, {'from': b, 'to': c, 'kind': 'flow', 'status': 'proposed'}])
    assert [(e['from'], e['to']) for e in edges] == [(a, b)], '확인 전(proposed) 관계에 길이 생김'
    assert not [p for p in found if p['level'] != 'info'], f'이름표 없는 관계가 문제로 잡힘: {found}'
    _, found = problems([{'from': a, 'to': b, 'kind': 'flow'}, {'from': b, 'to': a, 'kind': 'reference'}])
    assert any(p['level'] == 'warning' and '같은 두 연구동' in p['message'] for p in found), '겹친 관계를 못 잡음'
    _, found = problems([{'from': a, 'to': b, 'kind': 'flow', 'label': '아주 긴 이름표가 붙은 관계 설명입니다'}])
    assert any('자입니다' in p['message'] for p in found), '긴 이름표를 못 잡음'
    _, found = problems([{'from': a, 'to': a, 'kind': 'flow'}])
    assert any(p['level'] == 'error' for p in found), '자기 자신을 잇는 관계를 못 잡음'
    crowded = [dict(d, slot=[0, 0]) if d['folder'] in (a, b) else d for d in depts]
    _, found = problems([], crowded)
    assert any(p['level'] == 'error' and '같은 칸' in p['message'] for p in found), '겹친 칸을 못 잡음'
    row = [dict(d, slot=[i % 3, i // 3]) for i, d in enumerate(depts)]
    _, found = problems([{'from': row[0]['folder'], 'to': row[2]['folder'], 'kind': 'flow'}], row)
    assert not [p for p in found if p['level'] == 'error'], f'떨어진 두 연구동의 길이 다른 연구동 밑을 지남: {found}'
    bad = dict(base, relations=[{'from': a, 'to': b, 'kind': 'flow', 'status': 'maybe'}])
    assert any('status' in p['message'] for p in registry.validate(bad, root)), '잘못된 관계 status가 통과함'


def _build_step_cards(root, central):
    """건설 단계 카드: 처음에는 1단계 카드 한 장만, 검토 필요로."""
    import subprocess
    import sys
    script = root / central / 'scripts' / 'write_direction_cards.py'
    if not script.is_file():
        return
    subprocess.run([sys.executable, str(script)], check=True, capture_output=True)
    steps = sorted((root / central / 'outputs' / 'dashboard_cards' / 'central_setup').glob('build_step*/card.json'))
    assert [p.parent.name for p in steps] == ['build_step1'], [p.parent.name for p in steps]
    assert json.loads(steps[0].read_text(encoding='utf-8'))['status'] == 'needs_review'

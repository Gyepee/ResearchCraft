"""연구단지 단일 명령 진입점. 루트에서 `python researchcraft/campus.py <명령>`."""
from __future__ import annotations

import argparse
import shlex
import subprocess
import sys

from . import cards as cardlib
from . import checks, observe, registry, reviews, server, templates, update

DEFAULT_PORT = 8780
STATE_WORDS = {'complete': '생성 완료', 'needs_review': '검토 필요', 'handled': '처리 대기', 'resolved': '처리 끝'}


def cmd_cards(args):
    payload = server.state()
    rows = [c for c in payload['cards']
            if (not args.department or c['department'] == args.department)
            and c['state'] == args.status]
    for c in rows:
        who = ' · '.join(str(v) for v in (c['identity'].get('subject_id'), c['identity'].get('date'),
                                         c['identity'].get('item_id'), c['identity'].get('condition')) if v)
        print(f"- [{STATE_WORDS[c['state']]}] {c['department']} · {c['tool']} · {who}")
        if c.get('review'):
            print(f"  문제: {c['review']['issue']} · {'; '.join(c['review']['reasons'][:3])}")
        if c.get('decision'):
            d = c['decision']
            print(f"  내 판단: {reviews.WORDS.get(d['decision'], d['decision'])} · {d['note']} ({d['at']})")
        if c.get('answer'):
            print(f"  에이전트 답(사용자 확인 대기): {c['answer']['summary']}")
        print(f"  카드: {c['card_path']}")
        print(f"  근거: {', '.join(c.get('source') or []) or '카드 참조'}")
        print(f"  판단 키: {c['key']}")
    if not rows:
        print('해당 카드가 없습니다.')
    for err in payload['card_errors']:
        print(f"! 읽지 못한 카드: {err['path']} · {err['error']}", file=sys.stderr)


def cmd_resolve(args):
    data = registry.load()
    current, _ = cardlib.read_cards(registry.root(), registry.departments(data))
    result = reviews.resolve(registry.root(), registry.dashboard_owner(data), {c['key']: c for c in current},
                             args.keys, args.status, args.summary, args.report, args.agent)
    print(f"처리 기록 {result['recorded']}건 · {result['at']}")


def cmd_check(args):
    found = checks.check_all()
    if args.department:
        found = [f for f in found if f['department'] in ('', args.department)]
    for f in found:
        print(f"[{'오류' if f['level'] == 'error' else '주의'}] {f['path']} · {f['message']}")
    errors = sum(f['level'] == 'error' for f in found)
    print(f'오류 {errors}건 · 주의 {len(found) - errors}건')
    marks = checks.local_marks()
    if marks:
        listed = ', '.join(f'{path}({count})' for path, count in marks)
        print(f"[정보] 원본 규약 중 이 연구단지에서 고친 곳(「연구단지 수정」 표시) {sum(c for _, c in marks)}곳: {listed}")
    else:
        print('[정보] 원본 규약에 「연구단지 수정」 표시가 없습니다(원본 그대로이거나 표시 없이 고침 — engine-changes로 확인).')
    return 1 if errors else 0


def cmd_map_check(args):
    from . import campus_map
    data = registry.load()
    edges, problems = campus_map.analyze(data)
    word = {'error': '오류', 'warning': '주의', 'info': '참고'}
    for p in problems:
        print(f"[{word[p['level']]}] {p['message']}")
    errors = sum(p['level'] == 'error' for p in problems)
    warnings = sum(p['level'] == 'warning' for p in problems)
    proposed = [r for r in data.get('relations', []) if r.get('status') == 'proposed']
    print(f"관계망: 연구동 {len(data.get('departments', []))} · 길 {len(edges)} · 오류 {errors}건 · 주의 {warnings}건"
          + (f" · 확인 전 관계 {len(proposed)}건(길 없음)" if proposed else ''))
    if args.suggest:
        best, best_score = campus_map.suggest(data)
        now = {d['folder']: d.get('slot') for d in data['departments']}
        place = campus_map.layout(data['departments'])
        current = {f: [(x - 230) // 490, (y - campus_map.TOP_Y) // campus_map.ROW_STEP] for f, (x, y) in place.items()}
        moves = [(d['folder'], current[d['folder']], d['slot']) for d in best['departments'] if d['slot'] != current[d['folder']]]
        if not moves:
            print('지금 배치보다 나은 배치를 찾지 못했습니다.')
        else:
            _, after = campus_map.analyze(best)
            print(f"제안 배치(campus.json은 고치지 않았습니다. 연구자에게 확인받은 뒤 각 부처에 \"slot\"을 적으세요) · "
                  f"제안 뒤 오류 {sum(p['level'] == 'error' for p in after)}건 · 주의 {sum(p['level'] == 'warning' for p in after)}건:")
            for folder, old, new in moves:
                print(f'  {folder}: {old} → {new}' + ('' if now.get(folder) else ' (지금은 자동 배치)'))
    return 1 if errors else 0


def cmd_refresh_cards(args):
    data = registry.load()
    status = 0
    for dept in data['departments']:
        if args.department and dept['folder'] != args.department:
            continue
        for producer in dept.get('card_producers') or []:
            print(f"$ {producer['command']}", flush=True)
            argv = shlex.split(producer['command'])
            if argv and argv[0] in ('python', 'python3'):
                argv[0] = sys.executable  # 대시보드를 돌리는 같은 Python으로 실행
            code = subprocess.call(argv, cwd=registry.root())
            status = status or code
    return status


def build_parser():
    parser = argparse.ArgumentParser(prog='campus.py', description='연구단지 관측·카드·판단 기록')
    sub = parser.add_subparsers(dest='command', required=True)
    p = sub.add_parser('serve', help='대시보드 열기(127.0.0.1)')
    p.add_argument('--port', type=int, help='기본: campus.json의 dashboard_port(없으면 8780)')
    p = sub.add_parser('open', help='대시보드 서버가 없으면 뒤에서 띄우고 주소를 알린다(F5가 쓰는 명령)')
    p.add_argument('--port', type=int, help='기본: campus.json의 dashboard_port(없으면 8780)')
    sub.add_parser('observe', help='파일 수·용량·문서 변경을 관측하고 규약 점검 카드를 다시 쓴다')
    p = sub.add_parser('cards', help='에이전트용 카드 목록(화면과 같은 기준)')
    p.add_argument('--department')
    p.add_argument('--status', default='handled', choices=list(STATE_WORDS))
    p = sub.add_parser('resolve', help='처리 대기 카드에 에이전트 처리 기록을 남긴다')
    p.add_argument('keys', nargs='+')
    p.add_argument('--status', required=True, choices=reviews.FOLLOWUP_STATUSES)
    p.add_argument('--summary', required=True)
    p.add_argument('--report', help='서술을 남긴 문서 경로(예: Central/docs/log_handoffs.md)')
    p.add_argument('--agent', default='에이전트')
    p = sub.add_parser('check', help='폴더 구조·이름·md 제목·온톨로지 규약 점검')
    p.add_argument('--department')
    p = sub.add_parser('refresh-cards', help='campus.json의 card_producers를 실행해 카드를 다시 쓴다')
    p.add_argument('--department')
    p = sub.add_parser('new-department', help='빈 부처를 만들고 등록한다')
    p.add_argument('folder', help='영문 폴더 이름(대문자 시작, 예: SignalAnalysis)')
    p.add_argument('--label', required=True, help='화면 이름(연구자가 정함)')
    p.add_argument('--role', required=True, help='한 줄 역할')
    p.add_argument('--purpose', help='연구자의 답: 맡는 질문 또는 일(README 「왜 이 부처를 두는가」)')
    p.add_argument('--split-reason', help='연구자의 답: 다른 부처와 나누는 이유')
    p.add_argument('--done-when', help='연구자의 답: 끝나는 조건 또는 계속 운영하는 이유')
    p = sub.add_parser('build', help='연구자가 정한 경로로 ResearchCraft 전체를 옮겨 연구단지를 짓는다')
    p.add_argument('--path', required=True, help='연구자에게 확인받은 절대 경로(없거나 빈 폴더)')
    p.add_argument('--name', help='연구단지 이름(campus.json의 campus_name)')
    p = sub.add_parser('survey-data', help='카드 설계 전 자료 형식 검토(읽기만)')
    p.add_argument('target', help='자료 폴더 또는 파일')
    p.add_argument('--output', help='결과 md 경로(예: SignalAnalysis/docs/facts_raw_recordings_format.md). 이미 있으면 쓰지 않는다')
    sub.add_parser('version', help='엔진 판 번호')
    p = sub.add_parser('map-check', help='관계망(연구동 배치·길·이름표) 미관 점검. --suggest는 문제가 적은 배치 제안')
    p.add_argument('--suggest', action='store_true')
    sub.add_parser('engine-changes', help='이 연구단지에서 원본과 다르게 고친 엔진 파일과 commit(읽기만)')
    p = sub.add_parser('update', help='원본 저장소의 정해진 판에서 엔진 파일만 받아 온다')
    p.add_argument('--ref', required=True, help='태그(예: v0.2.0) 또는 upstream/main')
    p.add_argument('--remote', default='upstream')
    p.add_argument('--dry-run', action='store_true')
    sub.add_parser('selftest', help='임시 폴더에서 카드·판단·처리·관측 흐름을 시험')
    return parser


def main(argv=None):
    args = build_parser().parse_args(argv)
    if getattr(args, 'port', 0) is None:
        args.port = registry.load().get('dashboard_port', DEFAULT_PORT)
    if args.command == 'serve':
        server.serve(args.port)
    elif args.command == 'open':
        from . import launcher
        try:
            launcher.open_dashboard(args.port)
        except RuntimeError as exc:
            sys.exit(str(exc))
    elif args.command == 'observe':
        result = observe.observe()
        print(f"관측 {result['at']} · 부처 {result['departments']} · 문서 변경 {result['document_changes']}건 · "
              f"점검 카드 {result['check_cards']}장")
    elif args.command == 'cards':
        cmd_cards(args)
    elif args.command == 'resolve':
        cmd_resolve(args)
    elif args.command == 'check':
        sys.exit(cmd_check(args))
    elif args.command == 'refresh-cards':
        sys.exit(cmd_refresh_cards(args))
    elif args.command == 'new-department':
        path = templates.new_department(registry.root(), args.folder, args.label, args.role,
                                        purpose=args.purpose, split_reason=args.split_reason, done_when=args.done_when)
        print(f'만들고 등록함: {path} · 관계는 campus.json의 relations에서 정합니다')
    elif args.command == 'build':
        from . import build
        target, upstream, committed = build.build(args.path, args.name)
        print(f'연구단지를 지었습니다: {target}')
        print(f"엔진 원본(upstream): {upstream or '없음 — 나중에 git remote add upstream <주소>'}")
        if committed:
            print('첫 commit을 남겼습니다(로컬). 엔진 업데이트는 이 commit과 비교합니다.')
        else:
            print('첫 commit을 남기지 못했습니다(Git 사용자 이름·이메일 없음). 설정한 뒤 새 경로에서: '
                  'git add -A && git commit -m "연구단지 건설" — 첫 commit이 있어야 update가 동작합니다.')
        print('다음: cd ' + str(target) + ' && python researchcraft/campus.py check && python researchcraft/campus.py serve')
        print('그 뒤 중앙 부처 에이전트와 Central/docs/questions_campus_setup.md의 질문부터 대화를 시작하세요.')
    elif args.command == 'survey-data':
        from . import survey
        text = survey.survey(args.target)
        if args.output:
            from pathlib import Path
            out = Path(args.output)
            if out.exists():
                sys.exit(f'{out}가 이미 있습니다. 다른 이름을 쓰거나 기존 문서 끝에 직접 덧붙이세요.')
            out.parent.mkdir(parents=True, exist_ok=True)
            out.write_text(text, encoding='utf-8')
            print(f'썼습니다: {out}')
        else:
            print(text)
    elif args.command == 'version':
        print('ResearchCraft ' + update.current_version())
    elif args.command == 'map-check':
        sys.exit(cmd_map_check(args))
    elif args.command == 'engine-changes':
        text, code = update.engine_changes()
        print(text)
        sys.exit(code)
    elif args.command == 'update':
        try:
            update.update(args.ref, args.remote, args.dry_run)
        except RuntimeError as exc:
            sys.exit(str(exc))
    elif args.command == 'selftest':
        from . import selftest
        sys.exit(selftest.run())

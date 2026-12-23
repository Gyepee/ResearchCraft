"""루프백 전용 대시보드 서버. 표준 라이브러리만 쓴다.

GET  /                화면(researchcraft/dashboard). campus.json의 skin이 abyss_station이면 /station과 같다
GET  /classic         기본 대시보드(항상)
GET  /station         픽셀 우주정거장 화면(항상)
GET  /lagoon          석호 연구 도시 화면(항상). skin이 lagoon이면 / 와 같다
GET  /api/lagoon      석호 지도 배치, POST는 배치 저장
GET  /api/station     우주정거장 화면 자료, /api/station/resources는 Slurm(설정했을 때만)
GET  /api/state       등록부·관측 추이·문서 변경·카드와 상태
GET  /file?path=...   부처 outputs 안의 파일, docs 안의 md·csv만 연다
POST /api/decision    판단 저장(현재 판만, 최대 200장)
POST /api/observe     지금 관측
POST /api/priority    우주정거장 화면의 질문 우선순위
"""
from __future__ import annotations

import json
import mimetypes
import secrets
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, quote, urlsplit

from . import cards as cardlib
from . import lagoon, observe, registry, reviews, station

STATIC = Path(__file__).resolve().parents[1] / 'dashboard'
TEXT_TYPES = {'.md', '.csv', '.tsv', '.txt', '.json', '.log', '.py', '.sh', '.yaml', '.yml'}
MAX_BYTES = 50 * 1024 * 1024


def state(root=None):
    root = Path(root or registry.root())
    data = registry.load(root)
    owner = registry.dashboard_owner(data)
    depts = registry.departments(data)
    raw, errors = cardlib.read_cards(root, depts)
    decisions, followups = reviews.history(root, owner)
    out = []
    for card in raw:
        info = reviews.card_state(card, decisions, followups)
        base = '/file?path=' + quote(card['folder'] + '/')
        review = card.get('review') or {}
        out.append({
            **{k: card.get(k) for k in ('key', 'department', 'owner', 'tool', 'identity', 'status', 'title',
                                        'review', 'summary', 'details', 'parameters', 'source', 'revision', 'folder',
                                        'evidence_changed')},
            **info,
            'kind': card['tool'] + ('|' + review['issue'] if card['status'] == 'needs_review' else ''),
            'kind_label': (card.get('title') or card['tool']) if card['status'] == 'complete' else review.get('issue'),
            'figure_url': base + quote(card['figure']) if card.get('figure') else None,
            'link_urls': [{'label': item.get('label') or item['path'], 'url': '/file?path=' + quote(item['path']),
                           'path': item['path']} for item in card.get('links') or []],
            'card_path': card['folder'] + '/card.json',
        })
    history = observe.read_history(root, owner)
    from . import campus_map
    map_problems = [p for p in campus_map.analyze(data)[1] if p['level'] != 'info']
    return {'campus': data, 'version': version(), 'root': str(root.resolve()), 'status': data.get('status', 'built'), 'cards': out, 'card_errors': errors, 'history': history, 'map_problems': map_problems,
            'changes': observe.read_changes(root, owner), 'owner': owner,
            'generated_at': reviews.now(), 'last_observed': history[-1]['at'] if history else None}


def version():
    return (Path(__file__).resolve().parents[1] / 'VERSION').read_text(encoding='utf-8').strip()


def allowed_file(root, depts, relative):
    """outputs 안의 파일과 docs 안의 문서만. 상위 경로·링크 탈출을 막는다."""
    rel = Path(relative)
    if rel.is_absolute() or '..' in rel.parts or len(rel.parts) < 2 or rel.parts[0] not in depts:
        return None
    base = (Path(root) / rel.parts[0]).resolve()
    path = (Path(root) / rel).resolve()
    try:
        inner = path.relative_to(base).parts
    except ValueError:
        return None
    if inner in (('README.md',), ('AGENTS.md',)) and path.is_file():
        return path
    if not inner or inner[0] not in ('outputs', 'docs') or not path.is_file():
        return None
    if inner[0] == 'outputs' and inner[1:2] == ('review_records',):
        return None
    if inner[0] == 'docs' and path.suffix not in {'.md', '.csv', '.tsv', '.png', '.svg'}:
        return None
    return path


def serve(port=8780, root=None):
    root = Path(root or registry.root())
    token = secrets.token_urlsafe(32)

    class Handler(BaseHTTPRequestHandler):
        def log_message(self, *args):
            pass

        def send(self, body, ctype, status=200, extra=None):
            if isinstance(body, str):
                body = body.encode('utf-8')
            self.send_response(status)
            self.send_header('Content-Type', ctype)
            self.send_header('Content-Length', str(len(body)))
            self.send_header('Cache-Control', 'no-store')
            self.send_header('X-Content-Type-Options', 'nosniff')
            for key, value in (extra or {}).items():
                self.send_header(key, value)
            self.end_headers()
            self.wfile.write(body)

        def send_json(self, value, status=200):
            self.send(json.dumps(value, ensure_ascii=False), 'application/json; charset=utf-8', status)

        def skin(self):
            try:
                return registry.load(root).get('skin')
            except (OSError, ValueError):
                return None                                # 등록부 오류는 기본 화면이 알려 준다

        def do_GET(self):
            url = urlsplit(self.path)
            home = url.path in ('/', '/index.html')
            if url.path in ('/station', '/station/') or home and self.skin() == station.SKIN:
                self.send((STATIC / 'station' / 'index.html').read_bytes(), 'text/html; charset=utf-8')
            elif url.path in ('/lagoon', '/lagoon/') or home and self.skin() == lagoon.SKIN:
                self.send(lagoon.page(STATIC), 'text/html; charset=utf-8')
            elif home or url.path == '/classic':
                self.send((STATIC / 'index.html').read_bytes(), 'text/html; charset=utf-8')
            elif url.path.startswith('/static/'):
                name = url.path[len('/static/'):]
                path = (STATIC / name).resolve()
                try:
                    path.relative_to(STATIC.resolve())
                except ValueError:
                    return self.send('Not found', 'text/plain', 404)
                if not path.is_file():
                    return self.send('Not found', 'text/plain', 404)
                ctype = mimetypes.guess_type(name)[0] or 'text/plain'
                if name.endswith('.woff'):
                    ctype = 'font/woff'
                self.send(path.read_bytes(), ctype + ('; charset=utf-8' if ctype.startswith(('text/', 'application/javascript')) else ''))
            elif url.path == '/api/state':
                try:
                    payload = state(root)
                except (OSError, ValueError) as exc:
                    return self.send_json({'error': str(exc)}, 500)
                payload['token'] = token
                self.send_json(payload)
            elif url.path == '/api/lagoon':
                try:
                    self.send_json(lagoon.load(root))
                except (OSError, ValueError) as exc:
                    self.send(str(exc), 'text/plain; charset=utf-8', 500)
            elif url.path in ('/api/station', '/api/station/resources'):
                if self.headers.get('X-Campus-Token') != token:
                    return self.send_json({'error': 'Session expired'}, 403)
                try:
                    if url.path == '/api/station':
                        return self.send_json(station.brief(root))
                    conf = station.slurm(registry.load(root))
                    if conf is None:
                        return self.send('Not found', 'text/plain', 404)
                    from . import station_slurm
                    self.send_json(station_slurm.sample(conf))
                except (OSError, ValueError, TypeError) as exc:
                    self.send_json({'error': str(exc)}, 500)
            elif url.path == '/file':
                data = registry.load(root)
                rel = parse_qs(url.query).get('path', [''])[0]
                path = allowed_file(root, registry.departments(data), rel)
                if path is None:
                    return self.send('열 수 있는 파일이 아닙니다.', 'text/plain; charset=utf-8', 404)
                if path.stat().st_size > MAX_BYTES:
                    return self.send('파일이 큽니다. 기록된 경로에서 여세요: ' + rel, 'text/plain; charset=utf-8', 413)
                ctype = 'text/plain; charset=utf-8' if path.suffix in TEXT_TYPES else \
                    mimetypes.guess_type(path.name)[0] or 'application/octet-stream'
                self.send(path.read_bytes(), ctype, extra={'Content-Security-Policy': "default-src 'none'; img-src 'self'; style-src 'unsafe-inline'; sandbox"})
            else:
                self.send('Not found', 'text/plain', 404)

        def do_POST(self):
            if self.path not in ('/api/decision', '/api/observe', '/api/priority', '/api/lagoon'):
                return self.send('Not found', 'text/plain', 404)
            if self.headers.get('X-Campus-Token') != token:
                return self.send('Invalid token', 'text/plain', 403)
            host = self.headers.get('Host', '')
            if self.headers.get('Origin') not in ('http://' + host, None):
                return self.send('Invalid origin', 'text/plain', 403)
            try:
                length = int(self.headers.get('Content-Length', '0'))
                if not 0 < length <= 200000:
                    raise ValueError('잘못된 요청 크기')
                body = json.loads(self.rfile.read(length))
                if self.path == '/api/observe':
                    return self.send_json(observe.observe(root))
                if self.path == '/api/lagoon':
                    return self.send_json(lagoon.save(root, body))
                if self.path == '/api/priority':
                    return self.send_json(station.priorities(root, body))
                data = registry.load(root)
                owner = registry.dashboard_owner(data)
                current, _ = cardlib.read_cards(root, registry.departments(data))
                result = reviews.save_decision(root, owner, {c['key']: c for c in current}, body.get('items') or [],
                                               body.get('decision') or 'comment', body.get('note'))
                self.send_json(result)
            except (ValueError, KeyError, TypeError, OSError) as exc:
                self.send(str(exc), 'text/plain; charset=utf-8', 409 if '바뀌었습니다' in str(exc) else 400)

    print(f'http://127.0.0.1:{port}', flush=True)
    ThreadingHTTPServer(('127.0.0.1', port), Handler).serve_forever()

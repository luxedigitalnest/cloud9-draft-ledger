"""Loopback-only draft dashboard. No external services or dependencies."""
import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from engine import analyze, CHAMPIONS

PAGE = Path(__file__).with_name('index.html').read_bytes()


class Handler(BaseHTTPRequestHandler):
    def reply(self, status, content, kind='application/json'):
        self.send_response(status)
        self.send_header('Content-Type', kind)
        self.send_header('Content-Length', str(len(content)))
        self.send_header('Cache-Control', 'no-store')
        self.end_headers()
        self.wfile.write(content)

    def do_GET(self):
        if self.path == '/':
            self.reply(200, PAGE, 'text/html; charset=utf-8')
        elif self.path == '/api/catalog':
            self.reply(200, json.dumps(CHAMPIONS).encode())
        else:
            self.reply(404, b'{}')

    def do_POST(self):
        if self.path != '/api/analyze':
            self.reply(404, b'{}')
            return
        try:
            size = int(self.headers.get('Content-Length', '0'))
            if not 0 < size <= 8192:
                raise ValueError('Invalid request size')
            data = json.loads(self.rfile.read(size))
            result = analyze(data['history'], data['picks'], data['bans'], data['lane'], data.get('weights'))
            self.reply(200, json.dumps(result).encode())
        except (ValueError, KeyError, TypeError) as exc:
            self.reply(400, json.dumps({'error': str(exc)}).encode())

    def log_message(self, format, *args):
        pass


if __name__ == '__main__':
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument('--port', type=int, default=18766)
    server = ThreadingHTTPServer(('127.0.0.1', parser.parse_args().port), Handler)
    print(f'Draft Ledger: http://127.0.0.1:{server.server_port}', flush=True)
    server.serve_forever()

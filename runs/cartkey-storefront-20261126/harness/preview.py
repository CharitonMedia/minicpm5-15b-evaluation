"""Private static dashboard server serving only the live preview tree."""
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import re
import sys
from urllib.parse import urlsplit

SITE = Path(__file__).resolve().parents[1] / 'site'
ALLOWED = re.compile(r'(?:/|/index\.html|/dashboard\.html|/media-credits\.html|/designs\.json|/assets/aldis-cart-key\.webp|/assets/stillroom/[a-f0-9]{24}/\d{1,3}\.(?:webp|mp4|webm)|/thumbs/\d{3}\.jpg|/designs/\d{3}/index\.html)')


class Preview(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(SITE), **kwargs)

    def do_GET(self):
        self.send_preview(False)

    def do_HEAD(self):
        self.send_preview(True)

    def send_preview(self, head_only):
        url = urlsplit(self.path)
        if not ALLOWED.fullmatch(url.path):
            self.send_error(404)
            return
        if url.path in ('/', '/index.html') and (SITE/'dashboard.html').is_file() and (SITE/'dashboard.ready').exists():
            self.path = '/dashboard.html'
        super().do_HEAD() if head_only else super().do_GET()

    def end_headers(self):
        self.send_header('Cache-Control', 'no-store')
        self.send_header('X-Content-Type-Options', 'nosniff')
        self.send_header('Referrer-Policy', 'no-referrer')
        csp = "default-src 'none'; img-src 'self' data:; media-src 'self'; style-src 'self' 'unsafe-inline'; script-src 'self' 'unsafe-inline'; font-src 'self'; form-action 'none'; base-uri 'none'; object-src 'none'; "
        if self.path.startswith('/designs/'):
            csp += "connect-src 'none'; frame-src 'none'; frame-ancestors 'self'; sandbox allow-scripts"
        else:
            csp += "connect-src 'self'; frame-src 'self'; frame-ancestors 'self'"
        self.send_header('Content-Security-Policy', csp)
        super().end_headers()

    def list_directory(self, path):
        self.send_error(404)
        return None


if __name__ == '__main__':
    with ThreadingHTTPServer((sys.argv[1], int(sys.argv[2])), Preview) as server:
        server.serve_forever()

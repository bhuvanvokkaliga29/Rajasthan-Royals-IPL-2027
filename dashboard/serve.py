import http.server
import socketserver
import webbrowser
import os
import sys

PORT = 8080
DIRECTORY = os.path.join(os.path.dirname(os.path.abspath(__file__)))

class Handler(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=DIRECTORY, **kwargs)

def start_server():
    os.chdir(DIRECTORY)
    try:
        with socketserver.TCPServer(("", PORT), Handler) as httpd:
            url = f"http://localhost:{PORT}/index.html"
            print("=" * 70)
            print("  RAJASTHAN ROYALS — SUPERR SELECTOR SEASON 2 DASHBOARD SERVER")
            print("=" * 70)
            print(f"Server active at: {url}")
            print(f"Serving files from: {DIRECTORY}")
            print("Press Ctrl+C to terminate the server.\n")
            webbrowser.open(url)
            httpd.serve_forever()
    except OSError as e:
        if "address already in use" in str(e).lower() or e.errno == 10048:
            alt_port = 8081
            with socketserver.TCPServer(("", alt_port), Handler) as httpd:
                url = f"http://localhost:{alt_port}/index.html"
                print(f"Port {PORT} busy, running on: {url}")
                webbrowser.open(url)
                httpd.serve_forever()
        else:
            raise e

if __name__ == "__main__":
    start_server()

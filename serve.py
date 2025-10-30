# serve.py
import http.server
import socketserver
import webbrowser

PORT = 8000

with socketserver.TCPServer(("", PORT), http.server.SimpleHTTPRequestHandler) as httpd:
    print(f"Open: http://localhost:{PORT}/showcase.html")
    webbrowser.open(f'http://localhost:{PORT}/showcase.html')
    httpd.serve_forever()
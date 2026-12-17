"""Aplicação mínima para o Exercício 12: servidor HTTP que informa onde está rodando."""
import os
import platform
import socket
from http.server import BaseHTTPRequestHandler, HTTPServer


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        body = (
            "Ola do container DR2 TP3!\n"
            f"hostname={socket.gethostname()}\n"
            f"pid={os.getpid()}\n"
            f"python={platform.python_version()}\n"
            f"kernel={platform.release()}\n"
        ).encode()
        self.send_response(200)
        self.send_header("Content-Type", "text/plain; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)


if __name__ == "__main__":
    print("Servidor ouvindo na porta 8000", flush=True)
    HTTPServer(("0.0.0.0", 8000), Handler).serve_forever()

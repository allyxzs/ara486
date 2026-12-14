"""Servidor local da despensa: só 127.0.0.1:4860, API JSON 200/400/404/405."""
from __future__ import annotations

import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlparse

from . import __version__
from .core import (ErroDespensa, demo, listar, restaurar, scan, snapshot,
                   verificar)
from .web import pagina

PORTA = 4860
_ROTAS_GET = {"/", "/api/saude", "/api/demo"}
_ROTAS_POST = {"/api/scan", "/api/snapshot", "/api/listar",
               "/api/verificar", "/api/restaurar"}


def _exigir(corpo: dict, *campos: str) -> None:
    for campo in campos:
        if not str(corpo.get(campo) or "").strip():
            raise ErroDespensa(f"campo obrigatório ausente: {campo}")


class Manipulador(BaseHTTPRequestHandler):
    server_version = "ARA486/1.0"

    def log_message(self, *args):  # silêncio: despensa discreta
        pass

    def _json(self, status: int, dados) -> None:
        corpo = json.dumps(dados, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(corpo)))
        self.end_headers()
        self.wfile.write(corpo)

    def _erro(self, status: int, mensagem: str) -> None:
        self._json(status, {"erro": mensagem})

    def do_GET(self):
        rota = urlparse(self.path).path
        if rota in _ROTAS_POST:
            return self._erro(405, f"use POST em {rota}")
        if rota == "/":
            corpo = pagina().encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(corpo)))
            self.end_headers()
            self.wfile.write(corpo)
        elif rota == "/api/saude":
            self._json(200, {"ok": True, "agente": "ARA 486 Backup Local",
                             "versao": __version__, "porta": PORTA})
        elif rota == "/api/demo":
            self._json(200, demo())
        else:
            self._erro(404, f"rota desconhecida: {rota}")

    def do_POST(self):
        rota = urlparse(self.path).path
        if rota in _ROTAS_GET:
            return self._erro(405, f"use GET em {rota}")
        if rota not in _ROTAS_POST:
            return self._erro(404, f"rota desconhecida: {rota}")
        try:
            tamanho = int(self.headers.get("Content-Length") or 0)
            bruto = self.rfile.read(tamanho) if tamanho else b"{}"
            corpo = json.loads(bruto.decode("utf-8") or "{}")
            if not isinstance(corpo, dict):
                raise ErroDespensa("corpo deve ser um objeto JSON")
        except (ValueError, UnicodeDecodeError):
            return self._erro(400, "JSON inválido no corpo da requisição")
        try:
            if rota == "/api/scan":
                _exigir(corpo, "pasta")
                resultado = scan(corpo["pasta"])
            elif rota == "/api/snapshot":
                _exigir(corpo, "origem", "despensa")
                resultado = snapshot(corpo["origem"], corpo["despensa"],
                                     rotulo=str(corpo.get("rotulo") or ""))
            elif rota == "/api/listar":
                _exigir(corpo, "despensa")
                resultado = listar(corpo["despensa"])
            elif rota == "/api/verificar":
                _exigir(corpo, "despensa")
                resultado = verificar(corpo["despensa"], corpo.get("id") or None)
            else:  # /api/restaurar
                _exigir(corpo, "despensa", "id", "destino")
                resultado = restaurar(corpo["despensa"], corpo["id"],
                                      corpo["destino"],
                                      confirmar=bool(corpo.get("confirmar")))
        except ErroDespensa as exc:
            return self._erro(400, str(exc))
        except OSError as exc:
            return self._erro(400, f"erro de disco: {exc.strerror or exc}")
        self._json(200, resultado)

    def _metodo_errado(self):
        rota = urlparse(self.path).path
        if rota in _ROTAS_GET or rota in _ROTAS_POST:
            self._erro(405, f"método {self.command} não permitido em {rota}")
        else:
            self._erro(404, f"rota desconhecida: {rota}")

    do_PUT = _metodo_errado
    do_DELETE = _metodo_errado
    do_PATCH = _metodo_errado


def criar_servidor(porta: int = PORTA) -> ThreadingHTTPServer:
    return ThreadingHTTPServer(("127.0.0.1", porta), Manipulador)


def servir(porta: int = PORTA) -> None:
    servidor = criar_servidor(porta)
    print(f"ARA 486 Backup Local — despensa em http://127.0.0.1:{porta} "
          "(Ctrl+C para fechar)")
    try:
        servidor.serve_forever()
    except KeyboardInterrupt:
        print("\nDespensa fechada.")
    finally:
        servidor.server_close()

"""CLI do ARA 486: demo, snapshot, verificar, restaurar, listar,
comparar, scan, serve, grafico, help. Tudo local, sem rede."""
from __future__ import annotations

import json
import sys
from pathlib import Path

from .core import (ErroDespensa, comparar, demo, listar, restaurar, scan,
                   snapshot, verificar)
from .grafico import gerar_svg
from .report import (texto_demo, texto_lista, texto_scan, texto_snapshot,
                     texto_verificacao)
from .server import PORTA, servir

AJUDA = """ARA 486 · Backup Local — conserva de hoje, socorro de amanhã
Snapshots incrementais locais com SHA-256: só copia o que mudou.

Uso:
  ara486 demo [--json]                          demo determinística
  ara486 snapshot <origem> <despensa> [--rotulo TEXTO] [--id ID] [--json]
  ara486 listar <despensa> [--json]             potes na prateleira
  ara486 verificar <despensa> [id] [--json]     confere o lacre (hashes)
  ara486 restaurar <despensa> <id> <destino> [--confirmar] [--json]
                                                restaura p/ pasta de ensaio;
                                                destino não-vazio exige --confirmar
  ara486 comparar <despensa> <id-a> <id-b> [--json]
  ara486 scan <pasta> [--json]                  inventário com hashes, sem copiar
  ara486 serve                                  despensa web em 127.0.0.1:4860
  ara486 grafico [caminho]                      gera o SVG (padrão assets/grafico.svg)
  ara486 help                                   esta ajuda
"""


def _opcao(args: list[str], nome: str) -> str | None:
    if nome in args:
        i = args.index(nome)
        if i + 1 >= len(args):
            raise ErroDespensa(f"opção {nome} precisa de um valor")
        valor = args[i + 1]
        del args[i:i + 2]
        return valor
    return None


def main(argv: list[str] | None = None) -> int:
    args = list(sys.argv[1:] if argv is None else argv)
    comando = args.pop(0) if args else "help"
    quer_json = "--json" in args
    if quer_json:
        args.remove("--json")
    try:
        if comando in ("help", "--help", "-h"):
            print(AJUDA)
        elif comando == "demo":
            dados = demo()
            print(json.dumps(dados, ensure_ascii=False, indent=2)
                  if quer_json else texto_demo(dados), end="" if not quer_json else "\n")
        elif comando == "snapshot":
            rotulo = _opcao(args, "--rotulo") or ""
            snap_id = _opcao(args, "--id")
            if len(args) != 2:
                raise ErroDespensa("uso: snapshot <origem> <despensa> [--rotulo T] [--id ID]")
            m = snapshot(args[0], args[1], rotulo=rotulo, snapshot_id=snap_id)
            print(json.dumps(m, ensure_ascii=False, indent=2) if quer_json
                  else texto_snapshot(m), end="" if not quer_json else "\n")
        elif comando == "listar":
            if len(args) != 1:
                raise ErroDespensa("uso: listar <despensa>")
            itens = listar(args[0])
            print(json.dumps(itens, ensure_ascii=False, indent=2) if quer_json
                  else texto_lista(itens), end="" if not quer_json else "\n")
        elif comando == "verificar":
            if len(args) not in (1, 2):
                raise ErroDespensa("uso: verificar <despensa> [id]")
            v = verificar(args[0], args[1] if len(args) == 2 else None)
            print(json.dumps(v, ensure_ascii=False, indent=2) if quer_json
                  else texto_verificacao(v), end="" if not quer_json else "\n")
            return 0 if v["integro"] else 1
        elif comando == "restaurar":
            confirmar = "--confirmar" in args
            if confirmar:
                args.remove("--confirmar")
            if len(args) != 3:
                raise ErroDespensa("uso: restaurar <despensa> <id> <destino> [--confirmar]")
            r = restaurar(args[0], args[1], args[2], confirmar=confirmar)
            print(json.dumps(r, ensure_ascii=False, indent=2) if quer_json else
                  f"Ensaio pronto: {r['arquivos_restaurados']} arquivos "
                  f"({r['bytes_restaurados']} bytes) em {r['destino']}\n",
                  end="" if not quer_json else "\n")
        elif comando == "comparar":
            if len(args) != 3:
                raise ErroDespensa("uso: comparar <despensa> <id-a> <id-b>")
            c = comparar(args[0], args[1], args[2])
            print(json.dumps(c, ensure_ascii=False, indent=2) if quer_json else
                  f"De {c['de']} para {c['para']}: novos {c['novos']}, "
                  f"alterados {c['alterados']}, removidos {c['removidos']}, "
                  f"iguais {c['iguais']}\n",
                  end="" if not quer_json else "\n")
        elif comando == "scan":
            if len(args) != 1:
                raise ErroDespensa("uso: scan <pasta>")
            inv = scan(args[0])
            print(json.dumps(inv, ensure_ascii=False, indent=2) if quer_json
                  else texto_scan(inv), end="" if not quer_json else "\n")
        elif comando == "serve":
            servir(PORTA)
        elif comando == "grafico":
            destino = Path(args[0]) if args else Path("assets/grafico.svg")
            destino.parent.mkdir(parents=True, exist_ok=True)
            destino.write_text(gerar_svg(), encoding="utf-8")
            print(f"Gráfico guardado em {destino}")
        else:
            print(f"comando desconhecido: {comando}\n\n{AJUDA}", file=sys.stderr)
            return 2
    except ErroDespensa as exc:
        print(f"erro: {exc}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

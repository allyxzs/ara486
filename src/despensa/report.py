"""Etiquetas em texto: o relatório que a CLI imprime."""
from __future__ import annotations


def _etiqueta(m: dict) -> list[str]:
    return [
        f"[{m['id']}] {m['rotulo']}",
        f"    arquivos: {m['total_arquivos']} ({m['total_bytes']} bytes) · "
        f"copiados: {m['novos_objetos']} objetos ({m['bytes_copiados']} bytes) · "
        f"reutilizados: {m['reutilizados']} ({m['bytes_economizados']} bytes economizados)",
    ]


def texto_demo(d: dict) -> str:
    s1, s2 = d["snapshots"]
    v, c, r = d["verificacao"], d["comparacao"], d["restauracao"]
    linhas = [
        "ARA 486 BACKUP LOCAL — snapshots incrementais com SHA-256",
        "Conserva de hoje, socorro de amanhã",
        "Origem: projeto de exemplo embutido (pasta temporária de ensaio)",
        "",
        "Prateleira da despensa:",
        *_etiqueta(s1),
        *_etiqueta(s2),
        "",
        f"Entre as conservas: novos {c['novos']}, alterados {c['alterados']}, "
        f"removidos {c['removidos']}, iguais {c['iguais']}",
        f"Lacre da conserva {v['id']}: "
        + (f"íntegro ({v['conferidos']}/{v['total_arquivos']} arquivos conferidos)"
           if v["integro"] else
           f"PROBLEMA faltando={v['faltando']} corrompidos={v['corrompidos']}"),
        f"Ensaio de restauração da {r['id']}: {r['arquivos_restaurados']} arquivos, "
        f"{r['bytes_restaurados']} bytes, geleia recuperada: "
        + ("sim" if r["geleia_recuperada"] else "não"),
        "Nada saiu desta máquina: objetos e manifestos ficam na despensa local.",
    ]
    return "\n".join(linhas) + "\n"


def texto_snapshot(m: dict) -> str:
    return "\n".join(["Conserva guardada:", *_etiqueta(m)]) + "\n"


def texto_lista(itens: list[dict]) -> str:
    if not itens:
        return "Despensa vazia: nenhum snapshot guardado.\n"
    linhas = [f"Prateleira: {len(itens)} conserva(s)"]
    for m in itens:
        linhas += _etiqueta(m)
    return "\n".join(linhas) + "\n"


def texto_verificacao(v: dict) -> str:
    if v["integro"]:
        return (f"Lacre íntegro: {v['id']} ({v['rotulo']}) — "
                f"{v['conferidos']}/{v['total_arquivos']} arquivos conferidos.\n")
    return (f"LACRE ROMPIDO: {v['id']} ({v['rotulo']}) — "
            f"faltando {v['faltando']}, corrompidos {v['corrompidos']}.\n")


def texto_scan(inv: dict) -> str:
    linhas = [f"Inventário de {inv['origem']}: {inv['total_arquivos']} arquivos, "
              f"{inv['total_bytes']} bytes"]
    for a in inv["arquivos"]:
        linhas.append(f"  {a['sha256'][:12]}  {a['tamanho']:>8}  {a['caminho']}")
    if inv["ignorados"]:
        linhas.append(f"  ignorados (links): {inv['ignorados']}")
    return "\n".join(linhas) + "\n"

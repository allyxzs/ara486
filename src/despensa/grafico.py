"""Gráfico SVG determinístico: bytes copiados × economizados por conserva,
desenhado como potes numa prateleira. Gerado da demo, byte a byte estável."""
from __future__ import annotations

from .core import demo

_LARGURA, _ALTURA = 820, 380


def gerar_svg(dados: dict | None = None) -> str:
    d = dados or demo()
    snaps = d["snapshots"]
    teto = max(s["total_bytes"] for s in snaps) or 1
    altura_max = 210
    partes = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{_LARGURA}" '
        f'height="{_ALTURA}" viewBox="0 0 {_LARGURA} {_ALTURA}">',
        '<rect width="820" height="380" fill="#f3e9d2"/>',
        '<text x="410" y="42" text-anchor="middle" font-family="Georgia,serif" '
        'font-size="24" fill="#5a3a1e">Bytes por conserva — copiado × economizado</text>',
        '<text x="410" y="66" text-anchor="middle" font-family="Georgia,serif" '
        'font-size="14" fill="#8a6a45">ARA 486 Backup Local · demo determinística</text>',
    ]
    cores = ["#c0392b", "#d4820a"]
    for i, s in enumerate(snaps):
        x = 190 + i * 300
        h_total = round(altura_max * s["total_bytes"] / teto)
        h_copiado = round(altura_max * s["bytes_copiados"] / teto)
        base = 300
        # pote de vidro
        partes.append(
            f'<rect x="{x}" y="{base - h_total}" width="150" height="{h_total}" '
            f'rx="14" fill="#fdf6e3" stroke="#9b7b52" stroke-width="3"/>')
        # conteúdo copiado (embaixo) e economizado (vidro claro acima)
        partes.append(
            f'<rect x="{x + 6}" y="{base - h_copiado}" width="138" '
            f'height="{max(h_copiado - 6, 0)}" rx="10" fill="{cores[i]}" opacity="0.85"/>')
        # tampa de tecido xadrez
        partes.append(
            f'<rect x="{x - 8}" y="{base - h_total - 26}" width="166" height="26" '
            f'rx="6" fill="{cores[i]}"/>')
        for dx in range(0, 166, 18):
            partes.append(
                f'<rect x="{x - 8 + dx}" y="{base - h_total - 26}" width="9" '
                f'height="26" fill="#ffffff" opacity="0.45"/>')
        partes.append(
            f'<text x="{x + 75}" y="{base + 26}" text-anchor="middle" '
            f'font-family="Georgia,serif" font-size="15" fill="#5a3a1e">'
            f'{s["id"]} · {s["rotulo"]}</text>')
        partes.append(
            f'<text x="{x + 75}" y="{base + 48}" text-anchor="middle" '
            f'font-family="Georgia,serif" font-size="13" fill="#8a6a45">'
            f'copiados {s["bytes_copiados"]} B · economizados '
            f'{s["bytes_economizados"]} B</text>')
    # prateleira de madeira
    partes.append('<rect x="60" y="300" width="700" height="16" fill="#8a5a33"/>')
    partes.append('<rect x="60" y="300" width="700" height="5" fill="#a9744a"/>')
    partes.append('<rect x="90" y="316" width="18" height="34" fill="#6f4525"/>')
    partes.append('<rect x="712" y="316" width="18" height="34" fill="#6f4525"/>')
    partes.append('</svg>')
    return "\n".join(partes) + "\n"

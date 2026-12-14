#!/usr/bin/env python3
"""Gera assets/logo.svg, assets/print.png e assets/demo.gif (820×460)
a partir da saída real da demo, desenhando a despensa com PIL."""
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ / "src"))

from PIL import Image, ImageDraw, ImageFont  # noqa: E402

from despensa.core import demo  # noqa: E402
from despensa.report import texto_demo  # noqa: E402

L, A = 820, 460
FONTES = "/usr/share/fonts/truetype/dejavu/"
SERIF = FONTES + "DejaVuSerif.ttf"
SERIF_B = FONTES + "DejaVuSerif-Bold.ttf"
SERIF_I = FONTES + "DejaVuSerif-Italic.ttf"
MONO = FONTES + "DejaVuSansMono.ttf"


def fonte(caminho, tamanho):
    return ImageFont.truetype(caminho, tamanho)


def parede(d):
    d.rectangle([0, 0, L, A], fill=(241, 229, 203))
    for y in range(0, A, 6):
        d.line([0, y, L, y], fill=(235, 220, 190))
    d.ellipse([-90, -60, 240, 110], fill=(233, 216, 182))
    d.ellipse([620, 300, 920, 520], fill=(233, 216, 182))


def placa(d):
    d.line([250, 0, 250, 26], fill=(90, 90, 90), width=3)
    d.line([570, 0, 570, 26], fill=(90, 90, 90), width=3)
    d.rounded_rectangle([205, 24, 615, 104], 8, fill=(133, 88, 46),
                        outline=(95, 61, 30), width=3)
    for y in (44, 66, 88):
        d.line([214, y, 606, y], fill=(116, 74, 38), width=2)
    d.text((410, 52), "DESPENSA", font=fonte(SERIF_B, 30),
           fill=(247, 234, 208), anchor="mm")
    d.text((410, 84), "ARA 486 · Backup Local", font=fonte(SERIF_I, 16),
           fill=(236, 217, 180), anchor="mm")


def pote(img, x, base, w, h, doce, tecido, rotulo, sub, cheio=1.0):
    d = ImageDraw.Draw(img, "RGBA")
    topo = base - h
    # vidro
    d.rounded_rectangle([x, topo + 30, x + w, base], 16,
                        fill=(253, 248, 234, 235), outline=(120, 105, 80), width=3)
    altura = int((h - 42) * cheio)
    if altura > 4:
        d.rounded_rectangle([x + 6, base - 6 - altura, x + w - 6, base - 6], 12,
                            fill=doce + (225,))
        for cx, cy, r in ((0.3, 0.35, 15), (0.68, 0.6, 18), (0.45, 0.82, 12)):
            px, py = x + w * cx, base - 6 - altura * (1 - cy)
            d.ellipse([px - r, py - r, px + r, py + r], fill=(255, 255, 255, 55))
    d.rectangle([x + 12, topo + 42, x + 24, base - 16], fill=(255, 255, 255, 110))
    # tampa de tecido xadrez
    d.rounded_rectangle([x - 8, topo, x + w + 8, topo + 36], 8,
                        fill=tecido, outline=(90, 50, 25), width=2)
    for dx in range(0, w + 16, 22):
        d.rectangle([x - 8 + dx, topo, x + 3 + dx, topo + 36],
                    fill=(255, 255, 255, 105))
    for dy in (topo + 4, topo + 22):
        d.rectangle([x - 8, dy, x + w + 8, dy + 9], fill=(255, 255, 255, 80))
    d.line([x - 4, topo + 42, x + w + 4, topo + 42], fill=(138, 106, 60), width=5)
    # etiqueta manuscrita
    ey = topo + h // 2 - 6
    d.rounded_rectangle([x + 13, ey, x + w - 13, ey + 52], 3,
                        fill=(255, 248, 230), outline=(216, 196, 154), width=2)
    d.text((x + w / 2, ey + 17), rotulo, font=fonte(SERIF_I, 15),
           fill=(90, 58, 30), anchor="mm")
    d.text((x + w / 2, ey + 38), sub, font=fonte(SERIF_I, 11.5),
           fill=(138, 106, 69), anchor="mm")


def prateleira(d, y=356):
    d.rectangle([36, y, 784, y + 17], fill=(138, 90, 51))
    d.rectangle([36, y, 784, y + 5], fill=(176, 124, 72))
    for x in range(50, 730, 90):
        d.line([x, y + 10, x + 46, y + 10], fill=(105, 66, 34), width=2)
    for x, sinal in ((70, 1), (750, -1)):
        d.polygon([(x, y + 17), (x + 16 * sinal, y + 17), (x, y + 48)],
                  fill=(95, 61, 30))


def bilhete(d, linhas, x=492, y=128, w=292, h=214):
    d.rectangle([x + 5, y + 6, x + w + 5, y + h + 6], fill=(200, 178, 140))
    d.rectangle([x, y, x + w, y + h], fill=(255, 248, 230),
                outline=(216, 196, 154), width=2)
    d.rectangle([x + w // 2 - 8, y - 14, x + w // 2 + 8, y + 16],
                fill=(201, 154, 91), outline=(138, 106, 60))
    d.text((x + 16, y + 14), "bilhete da despensa", font=fonte(SERIF_I, 16),
           fill=(90, 58, 30))
    for i, linha in enumerate(linhas):
        d.text((x + 16, y + 46 + i * 24), linha, font=fonte(MONO, 12.5),
               fill=(74, 48, 24))


def cena(dados, etapa, legenda):
    img = Image.new("RGB", (L, A), (241, 229, 203))
    d = ImageDraw.Draw(img, "RGBA")
    parede(d)
    placa(d)
    s1, s2 = dados["snapshots"]
    if etapa >= 1:
        pote(img, 74, 356, 132, 196, (192, 57, 43), (163, 59, 46),
             "primeira", "conserva · 09h", 1.0)
    if etapa >= 2:
        pote(img, 252, 356, 132, 196, (212, 130, 10), (179, 92, 30),
             "depois da", "feira · 18h",
             s2["bytes_copiados"] / s2["total_bytes"])
    if etapa >= 3:
        bilhete(d, [
            f"1ª: {s1['total_arquivos']} arq · {s1['bytes_copiados']} B copiados",
            f"2ª: {s2['novos_objetos']} objetos · {s2['bytes_copiados']} B copiados",
            f"    {s2['reutilizados']} reutilizados · {s2['bytes_economizados']} B poupados",
            "lacre: íntegro (5/5)",
            "geleia recuperada: sim",
            "nada saiu da máquina",
        ])
    prateleira(d)
    d.rectangle([0, A - 44, L, A], fill=(74, 48, 24))
    d.text((410, A - 22), legenda, font=fonte(MONO, 15),
           fill=(247, 234, 208), anchor="mm")
    return img


LOGO = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 160 160">
<rect x="18" y="34" width="124" height="112" rx="18" fill="#fdf8ea" stroke="#786950" stroke-width="5"/>
<rect x="27" y="66" width="106" height="71" rx="13" fill="#c0392b"/>
<circle cx="55" cy="92" r="13" fill="#ffffff" opacity="0.28"/>
<circle cx="102" cy="112" r="16" fill="#7d1f14" opacity="0.35"/>
<rect x="8" y="10" width="144" height="34" rx="9" fill="#a33b2e"/>
<g fill="#ffffff" opacity="0.5">
<rect x="24" y="10" width="13" height="34"/><rect x="58" y="10" width="13" height="34"/>
<rect x="92" y="10" width="13" height="34"/><rect x="126" y="10" width="13" height="34"/>
<rect x="8" y="17" width="144" height="10"/>
</g>
<rect x="14" y="48" width="132" height="6" rx="3" fill="#8a6a3c"/>
<g transform="rotate(-3 80 100)">
<rect x="42" y="82" width="76" height="38" rx="3" fill="#fff8e6" stroke="#d8c49a" stroke-width="2"/>
<text x="80" y="99" text-anchor="middle" font-family="Georgia,serif" font-style="italic" font-size="14" fill="#5a3a1e">486</text>
<text x="80" y="114" text-anchor="middle" font-family="Georgia,serif" font-style="italic" font-size="10" fill="#8a6a45">backup local</text>
</g>
</svg>
"""


def main():
    dados = demo()
    linhas = [l for l in texto_demo(dados).splitlines() if l.strip()]
    assert any("122 bytes" in l for l in linhas), "demo mudou: confira as âncoras"
    assets = RAIZ / "assets"
    assets.mkdir(exist_ok=True)
    (assets / "logo.svg").write_text(LOGO, encoding="utf-8")
    cena(dados, 3, "conserva de hoje, socorro de amanhã").save(assets / "print.png")
    quadros = [
        cena(dados, 0, "$ ./bin/ara486 demo"),
        cena(dados, 1, "[2026-12-14-0900] primeira conserva — 5 arquivos, 231 B"),
        cena(dados, 1, "copiados: 5 objetos (231 bytes)"),
        cena(dados, 2, "[2026-12-14-1800] depois da feira — só mudou o resto"),
        cena(dados, 2, "copiados: 2 objetos (122 B) · reutilizados: 3 (127 B)"),
        cena(dados, 3, "lacre íntegro (5/5) · geleia recuperada no ensaio: sim"),
        cena(dados, 3, "conserva de hoje, socorro de amanhã"),
    ]
    quadros[0].save(assets / "demo.gif", save_all=True,
                    append_images=quadros[1:], duration=1100, loop=0)
    print("assets gerados: logo.svg, print.png, demo.gif (820x460)")


if __name__ == "__main__":
    main()

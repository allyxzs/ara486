"""ARA 486 Backup Local — snapshots incrementais locais com SHA-256.

Modelo de armazenamento (tudo no disco do usuário, sem rede):

    <despensa>/
      objetos/<2 primeiros hex>/<sha256>   conteúdo endereçado pelo hash
      snapshots/<id>/manifesto.json         etiqueta da conserva

Como o objeto é endereçado pelo próprio hash, um arquivo que não mudou
entre snapshots já está na despensa: só o conteúdo novo é copiado.
Restaurar escreve numa pasta de ensaio e nunca sobrescreve uma pasta
não-vazia sem confirmação explícita.
"""
from __future__ import annotations

import hashlib
import json
import os
import re
import shutil
import tempfile
from datetime import datetime
from pathlib import Path

_ID_OK = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]{0,63}$")
_BLOCO = 1024 * 64


class ErroDespensa(ValueError):
    """Entrada inválida ou operação recusada (vira 400 na API)."""


def sha256_arquivo(caminho: Path) -> str:
    h = hashlib.sha256()
    with open(caminho, "rb") as fh:
        for bloco in iter(lambda: fh.read(_BLOCO), b""):
            h.update(bloco)
    return h.hexdigest()


def sha256_bytes(dados: bytes) -> str:
    return hashlib.sha256(dados).hexdigest()


def _validar_id(snapshot_id: str) -> str:
    if not _ID_OK.match(snapshot_id or "") or ".." in snapshot_id:
        raise ErroDespensa(
            "id de snapshot inválido: use letras, números, '.', '_' ou '-' "
            "(máx. 64 caracteres, sem '..')")
    return snapshot_id


def scan(origem: str | Path) -> dict:
    """Inventaria uma pasta: caminho relativo, tamanho e SHA-256 de cada
    arquivo, em ordem estável. Links simbólicos não são seguidos (ficam
    listados em ``ignorados``) para o backup nunca vazar da origem."""
    raiz = Path(origem).expanduser()
    if not raiz.exists():
        raise ErroDespensa(f"origem não existe: {origem}")
    if not raiz.is_dir():
        raise ErroDespensa(f"origem não é uma pasta: {origem}")
    arquivos, pastas, ignorados = [], [], []
    for dirpath, dirnames, filenames in os.walk(raiz, followlinks=False):
        dirnames.sort()
        atual = Path(dirpath)
        # Links para pastas aparecem em dirnames: não descer neles.
        for nome in list(dirnames):
            if (atual / nome).is_symlink():
                ignorados.append((atual / nome).relative_to(raiz).as_posix())
                dirnames.remove(nome)
        rel = atual.relative_to(raiz).as_posix()
        if rel != ".":
            pastas.append(rel)
        for nome in sorted(filenames):
            caminho = atual / nome
            rel_arq = caminho.relative_to(raiz).as_posix()
            if caminho.is_symlink() or not caminho.is_file():
                ignorados.append(rel_arq)
                continue
            arquivos.append({
                "caminho": rel_arq,
                "tamanho": caminho.stat().st_size,
                "sha256": sha256_arquivo(caminho),
            })
    arquivos.sort(key=lambda a: a["caminho"])
    return {
        "origem": raiz.name or str(raiz),
        "arquivos": arquivos,
        "pastas": sorted(pastas),
        "ignorados": sorted(ignorados),
        "total_arquivos": len(arquivos),
        "total_bytes": sum(a["tamanho"] for a in arquivos),
    }


def _caminho_objeto(despensa: Path, digest: str) -> Path:
    return despensa / "objetos" / digest[:2] / digest


def _caminho_manifesto(despensa: Path, snapshot_id: str) -> Path:
    return despensa / "snapshots" / _validar_id(snapshot_id) / "manifesto.json"


def _novo_id(despensa: Path, agora: datetime) -> str:
    base = agora.strftime("%Y-%m-%d-%H%M%S")
    candidato, n = base, 2
    while (despensa / "snapshots" / candidato).exists():
        candidato = f"{base}-{n}"
        n += 1
    return candidato


def snapshot(origem: str | Path, despensa: str | Path,
             rotulo: str = "", snapshot_id: str | None = None,
             criado_em: str | None = None) -> dict:
    """Guarda uma conserva: copia só os objetos que ainda não existem na
    despensa e escreve o manifesto do snapshot."""
    raiz = Path(origem).expanduser()
    cofre = Path(despensa).expanduser()
    if raiz.resolve() == cofre.resolve() or _dentro(cofre, raiz):
        raise ErroDespensa(
            "a despensa não pode ficar dentro da origem (o backup "
            "tentaria guardar a si mesmo)")
    inventario = scan(raiz)
    if snapshot_id:
        _validar_id(snapshot_id)
        if (cofre / "snapshots" / snapshot_id).exists():
            raise ErroDespensa(f"já existe um snapshot com id {snapshot_id!r}")
    else:
        snapshot_id = _novo_id(cofre, datetime.now())
    novos = reutilizados = bytes_copiados = bytes_economizados = 0
    vistos: set[str] = set()
    for arq in inventario["arquivos"]:
        digest = arq["sha256"]
        destino = _caminho_objeto(cofre, digest)
        if digest in vistos or destino.exists():
            reutilizados += 1
            bytes_economizados += arq["tamanho"]
            continue
        vistos.add(digest)
        destino.parent.mkdir(parents=True, exist_ok=True)
        # Escreve em temporário e renomeia: objeto nunca fica pela metade.
        fd, tmp = tempfile.mkstemp(prefix="ara486-", dir=str(destino.parent))
        try:
            with os.fdopen(fd, "wb") as saida, \
                    open(raiz / arq["caminho"], "rb") as entrada:
                shutil.copyfileobj(entrada, saida, _BLOCO)
            if sha256_arquivo(Path(tmp)) != digest:
                raise ErroDespensa(
                    f"arquivo mudou durante a cópia: {arq['caminho']}")
            os.replace(tmp, destino)
        except BaseException:
            if os.path.exists(tmp):
                os.unlink(tmp)
            raise
        novos += 1
        bytes_copiados += arq["tamanho"]
    manifesto = {
        "id": snapshot_id,
        "rotulo": rotulo or snapshot_id,
        "criado_em": criado_em or datetime.now().isoformat(timespec="seconds"),
        "origem": inventario["origem"],
        "arquivos": inventario["arquivos"],
        "pastas": inventario["pastas"],
        "ignorados": inventario["ignorados"],
        "total_arquivos": inventario["total_arquivos"],
        "total_bytes": inventario["total_bytes"],
        "novos_objetos": novos,
        "reutilizados": reutilizados,
        "bytes_copiados": bytes_copiados,
        "bytes_economizados": bytes_economizados,
    }
    caminho = _caminho_manifesto(cofre, snapshot_id)
    caminho.parent.mkdir(parents=True, exist_ok=True)
    caminho.write_text(json.dumps(manifesto, ensure_ascii=False, indent=2,
                                  sort_keys=True) + "\n", encoding="utf-8")
    return manifesto


def _dentro(filho: Path, pai: Path) -> bool:
    try:
        filho.resolve().relative_to(pai.resolve())
        return True
    except ValueError:
        return False


def listar(despensa: str | Path) -> list[dict]:
    cofre = Path(despensa).expanduser()
    pasta = cofre / "snapshots"
    if not pasta.is_dir():
        return []
    itens = []
    for manifesto_path in sorted(pasta.glob("*/manifesto.json")):
        m = json.loads(manifesto_path.read_text(encoding="utf-8"))
        itens.append({k: m[k] for k in (
            "id", "rotulo", "criado_em", "origem", "total_arquivos",
            "total_bytes", "novos_objetos", "reutilizados",
            "bytes_copiados", "bytes_economizados")})
    return sorted(itens, key=lambda m: (m["criado_em"], m["id"]))


def carregar(despensa: str | Path, snapshot_id: str | None = None) -> dict:
    cofre = Path(despensa).expanduser()
    if snapshot_id is None:
        itens = listar(cofre)
        if not itens:
            raise ErroDespensa("despensa vazia: nenhum snapshot guardado")
        snapshot_id = itens[-1]["id"]
    caminho = _caminho_manifesto(cofre, snapshot_id)
    if not caminho.is_file():
        raise ErroDespensa(f"snapshot não encontrado: {snapshot_id}")
    return json.loads(caminho.read_text(encoding="utf-8"))


def verificar(despensa: str | Path, snapshot_id: str | None = None) -> dict:
    """Confere o lacre: cada objeto do manifesto existe e o hash bate."""
    cofre = Path(despensa).expanduser()
    m = carregar(cofre, snapshot_id)
    faltando, corrompidos, conferidos = [], [], 0
    for arq in m["arquivos"]:
        objeto = _caminho_objeto(cofre, arq["sha256"])
        if not objeto.is_file():
            faltando.append(arq["caminho"])
        elif objeto.stat().st_size != arq["tamanho"] or \
                sha256_arquivo(objeto) != arq["sha256"]:
            corrompidos.append(arq["caminho"])
        else:
            conferidos += 1
    return {
        "id": m["id"], "rotulo": m["rotulo"],
        "total_arquivos": m["total_arquivos"], "conferidos": conferidos,
        "faltando": faltando, "corrompidos": corrompidos,
        "integro": not faltando and not corrompidos,
    }


def restaurar(despensa: str | Path, snapshot_id: str,
              destino: str | Path, confirmar: bool = False) -> dict:
    """Restaura para uma pasta de ensaio. Pasta destino não-vazia só é
    sobrescrita com ``confirmar=True``; snapshot corrompido não restaura."""
    cofre = Path(despensa).expanduser()
    alvo = Path(destino).expanduser()
    if _dentro(alvo, cofre) or alvo.resolve() == cofre.resolve():
        raise ErroDespensa("o destino não pode ficar dentro da despensa")
    m = carregar(cofre, snapshot_id)
    laudo = verificar(cofre, snapshot_id)
    if not laudo["integro"]:
        raise ErroDespensa(
            "snapshot não está íntegro (faltando: "
            f"{laudo['faltando']}, corrompidos: {laudo['corrompidos']}); "
            "restauração recusada")
    if alvo.exists() and any(alvo.iterdir()) and not confirmar:
        raise ErroDespensa(
            "destino já existe e não está vazio; restaure para uma pasta "
            "de ensaio nova ou confirme explicitamente (--confirmar)")
    alvo.mkdir(parents=True, exist_ok=True)
    for pasta in m["pastas"]:
        (alvo / pasta).mkdir(parents=True, exist_ok=True)
    for arq in m["arquivos"]:
        saida = alvo / arq["caminho"]
        saida.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(_caminho_objeto(cofre, arq["sha256"]), saida)
        if sha256_arquivo(saida) != arq["sha256"]:
            raise ErroDespensa(f"hash divergiu ao restaurar {arq['caminho']}")
    return {
        "id": m["id"], "rotulo": m["rotulo"], "destino": str(alvo),
        "arquivos_restaurados": m["total_arquivos"],
        "bytes_restaurados": m["total_bytes"],
    }


def comparar(despensa: str | Path, id_a: str, id_b: str) -> dict:
    """Diferença entre duas conservas: novos, alterados, removidos, iguais."""
    a = {x["caminho"]: x["sha256"] for x in carregar(despensa, id_a)["arquivos"]}
    b = {x["caminho"]: x["sha256"] for x in carregar(despensa, id_b)["arquivos"]}
    return {
        "de": id_a, "para": id_b,
        "novos": sorted(set(b) - set(a)),
        "removidos": sorted(set(a) - set(b)),
        "alterados": sorted(c for c in set(a) & set(b) if a[c] != b[c]),
        "iguais": sum(1 for c in set(a) & set(b) if a[c] == b[c]),
    }


# ---------------------------------------------------------------- demo
_ARQUIVOS_DEMO_V1 = {
    "notas.md": "# Caderno da despensa\n\n- guardar conserva toda sexta\n",
    "receitas/bolo-de-cenoura.txt": "bolo de cenoura\n3 cenouras\n2 xicaras de farinha\n",
    "receitas/geleia-de-morango.txt": "geleia de morango\n500 g de morango\n250 g de acucar\n",
    "codigo/app.py": "def main():\n    print('despensa aberta')\n",
    "codigo/util.py": "def lacre():\n    return 'bem fechado'\n",
}
# v2: notas.md muda, geleia sai, compota entra; o resto fica igual.
_ARQUIVOS_DEMO_V2 = {
    "notas.md": "# Caderno da despensa\n\n- guardar conserva toda sexta\n- provar a compota no domingo\n",
    "receitas/bolo-de-cenoura.txt": _ARQUIVOS_DEMO_V1["receitas/bolo-de-cenoura.txt"],
    "receitas/compota-de-pera.txt": "compota de pera\n4 peras\ncanela e cravo\n",
    "codigo/app.py": _ARQUIVOS_DEMO_V1["codigo/app.py"],
    "codigo/util.py": _ARQUIVOS_DEMO_V1["codigo/util.py"],
}


def _escrever(raiz: Path, arquivos: dict) -> None:
    for rel, texto in arquivos.items():
        caminho = raiz / rel
        caminho.parent.mkdir(parents=True, exist_ok=True)
        caminho.write_text(texto, encoding="utf-8")


def demo() -> dict:
    """Demo determinística: monta um projetinho fixo numa pasta temporária,
    guarda duas conservas, confere o lacre e ensaia a restauração.
    Nenhum caminho temporário nem relógio entra no resultado."""
    with tempfile.TemporaryDirectory(prefix="ara486-demo-") as tmp:
        base = Path(tmp)
        origem, cofre, ensaio = base / "projeto", base / "despensa", base / "ensaio"
        _escrever(origem, _ARQUIVOS_DEMO_V1)
        s1 = snapshot(origem, cofre, rotulo="primeira conserva",
                      snapshot_id="2026-12-14-0900",
                      criado_em="2026-12-14T09:00:00")
        # Apaga tudo e reescreve a v2 (geleia removida de verdade).
        shutil.rmtree(origem)
        _escrever(origem, _ARQUIVOS_DEMO_V2)
        s2 = snapshot(origem, cofre, rotulo="depois da feira",
                      snapshot_id="2026-12-14-1800",
                      criado_em="2026-12-14T18:00:00")
        laudo = verificar(cofre, s2["id"])
        diff = comparar(cofre, s1["id"], s2["id"])
        restauro = restaurar(cofre, s1["id"], ensaio)
        geleia = ensaio / "receitas" / "geleia-de-morango.txt"
        return {
            "snapshots": [s1, s2],
            "verificacao": laudo,
            "comparacao": diff,
            "restauracao": {
                "id": restauro["id"],
                "arquivos_restaurados": restauro["arquivos_restaurados"],
                "bytes_restaurados": restauro["bytes_restaurados"],
                "geleia_recuperada": geleia.is_file(),
            },
        }

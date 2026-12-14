import hashlib
import json
import sys
import tempfile
import threading
import unittest
import urllib.error
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from despensa.core import (ErroDespensa, carregar, comparar, demo, listar,
                           restaurar, scan, sha256_bytes, snapshot, verificar)
from despensa.grafico import gerar_svg
from despensa.server import criar_servidor
from despensa.web import pagina

RAIZ = Path(__file__).resolve().parents[1]


def escrever(raiz: Path, arquivos: dict) -> None:
    for rel, texto in arquivos.items():
        caminho = raiz / rel
        caminho.parent.mkdir(parents=True, exist_ok=True)
        caminho.write_text(texto, encoding="utf-8")


class Base(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory(prefix="ara486-teste-")
        self.base = Path(self._tmp.name)
        self.origem = self.base / "projeto"
        self.cofre = self.base / "despensa"
        escrever(self.origem, {"a.txt": "alfa\n", "sub/b.txt": "beta\n"})

    def tearDown(self):
        self._tmp.cleanup()


class TestScanEHash(Base):
    def test_sha256_conhecido(self):
        self.assertEqual(
            sha256_bytes(b"abc"),
            "ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad")

    def test_scan_ordenado_com_hashes(self):
        inv = scan(self.origem)
        self.assertEqual([a["caminho"] for a in inv["arquivos"]],
                         ["a.txt", "sub/b.txt"])
        self.assertEqual(inv["total_bytes"], 10)
        self.assertEqual(inv["arquivos"][0]["sha256"],
                         hashlib.sha256(b"alfa\n").hexdigest())

    def test_scan_recusa_inexistente(self):
        with self.assertRaises(ErroDespensa):
            scan(self.base / "nao-existe")

    def test_scan_nao_segue_link(self):
        fora = self.base / "fora.txt"
        fora.write_text("segredo\n", encoding="utf-8")
        try:
            (self.origem / "atalho.txt").symlink_to(fora)
        except OSError:
            self.skipTest("sem permissão para symlink")
        inv = scan(self.origem)
        self.assertEqual(inv["ignorados"], ["atalho.txt"])
        self.assertEqual(inv["total_arquivos"], 2)


class TestSnapshot(Base):
    def test_primeiro_snapshot_copia_tudo(self):
        m = snapshot(self.origem, self.cofre, rotulo="um", snapshot_id="s1",
                     criado_em="2026-12-14T09:00:00")
        self.assertEqual((m["novos_objetos"], m["bytes_copiados"],
                          m["reutilizados"]), (2, 10, 0))
        manifesto = self.cofre / "snapshots" / "s1" / "manifesto.json"
        self.assertEqual(json.loads(manifesto.read_text())["rotulo"], "um")

    def test_incremental_so_copia_o_que_mudou(self):
        snapshot(self.origem, self.cofre, snapshot_id="s1")
        escrever(self.origem, {"a.txt": "alfa dois\n"})
        m = snapshot(self.origem, self.cofre, snapshot_id="s2")
        self.assertEqual((m["novos_objetos"], m["bytes_copiados"]), (1, 10))
        self.assertEqual((m["reutilizados"], m["bytes_economizados"]), (1, 5))

    def test_conteudo_repetido_vira_um_objeto(self):
        escrever(self.origem, {"copia.txt": "alfa\n"})
        m = snapshot(self.origem, self.cofre, snapshot_id="s1")
        self.assertEqual(m["novos_objetos"], 2)
        self.assertEqual(m["reutilizados"], 1)
        objetos = list((self.cofre / "objetos").rglob("*"))
        self.assertEqual(len([o for o in objetos if o.is_file()]), 2)

    def test_id_duplicado_e_invalido_recusados(self):
        snapshot(self.origem, self.cofre, snapshot_id="s1")
        with self.assertRaises(ErroDespensa):
            snapshot(self.origem, self.cofre, snapshot_id="s1")
        with self.assertRaises(ErroDespensa):
            snapshot(self.origem, self.cofre, snapshot_id="../fuga")

    def test_despensa_dentro_da_origem_recusada(self):
        with self.assertRaises(ErroDespensa):
            snapshot(self.origem, self.origem / "despensa")

    def test_listar_e_carregar_ultimo(self):
        snapshot(self.origem, self.cofre, rotulo="um", snapshot_id="s1",
                 criado_em="2026-12-14T09:00:00")
        snapshot(self.origem, self.cofre, rotulo="dois", snapshot_id="s2",
                 criado_em="2026-12-14T18:00:00")
        self.assertEqual([i["id"] for i in listar(self.cofre)], ["s1", "s2"])
        self.assertEqual(carregar(self.cofre)["id"], "s2")
        self.assertEqual(listar(self.base / "vazia"), [])


class TestVerificarERestaurar(Base):
    def setUp(self):
        super().setUp()
        snapshot(self.origem, self.cofre, rotulo="um", snapshot_id="s1")

    def test_lacre_integro(self):
        v = verificar(self.cofre, "s1")
        self.assertTrue(v["integro"])
        self.assertEqual(v["conferidos"], 2)

    def test_objeto_corrompido_e_faltando(self):
        m = carregar(self.cofre, "s1")
        digest = m["arquivos"][0]["sha256"]
        objeto = self.cofre / "objetos" / digest[:2] / digest
        objeto.write_bytes(b"adulterado!")
        v = verificar(self.cofre, "s1")
        self.assertFalse(v["integro"])
        self.assertEqual(v["corrompidos"], ["a.txt"])
        objeto.unlink()
        self.assertEqual(verificar(self.cofre, "s1")["faltando"], ["a.txt"])

    def test_restaurar_para_ensaio(self):
        destino = self.base / "ensaio"
        r = restaurar(self.cofre, "s1", destino)
        self.assertEqual(r["arquivos_restaurados"], 2)
        self.assertEqual((destino / "sub" / "b.txt").read_text(), "beta\n")

    def test_restaurar_nao_sobrescreve_sem_confirmar(self):
        destino = self.base / "ocupado"
        escrever(destino, {"a.txt": "original intocado\n"})
        with self.assertRaises(ErroDespensa):
            restaurar(self.cofre, "s1", destino)
        self.assertEqual((destino / "a.txt").read_text(), "original intocado\n")
        restaurar(self.cofre, "s1", destino, confirmar=True)
        self.assertEqual((destino / "a.txt").read_text(), "alfa\n")

    def test_restaurar_corrompido_recusado(self):
        m = carregar(self.cofre, "s1")
        digest = m["arquivos"][0]["sha256"]
        (self.cofre / "objetos" / digest[:2] / digest).write_bytes(b"x" * 5)
        with self.assertRaises(ErroDespensa):
            restaurar(self.cofre, "s1", self.base / "ensaio")

    def test_comparar(self):
        escrever(self.origem, {"a.txt": "mudou\n", "c.txt": "novo\n"})
        (self.origem / "sub" / "b.txt").unlink()
        snapshot(self.origem, self.cofre, snapshot_id="s2")
        c = comparar(self.cofre, "s1", "s2")
        self.assertEqual(c["novos"], ["c.txt"])
        self.assertEqual(c["alterados"], ["a.txt"])
        self.assertEqual(c["removidos"], ["sub/b.txt"])
        self.assertEqual(c["iguais"], 0)


class TestDemoGraficoWeb(unittest.TestCase):
    def test_demo_ancoras_e_deterministica(self):
        d1, d2 = demo(), demo()
        self.assertEqual(d1, d2)
        s1, s2 = d1["snapshots"]
        self.assertEqual((s1["total_arquivos"], s1["total_bytes"],
                          s1["bytes_copiados"]), (5, 231, 231))
        self.assertEqual((s2["total_bytes"], s2["novos_objetos"],
                          s2["bytes_copiados"], s2["reutilizados"],
                          s2["bytes_economizados"]), (249, 2, 122, 3, 127))
        self.assertEqual(d1["comparacao"]["iguais"], 3)
        self.assertTrue(d1["verificacao"]["integro"])
        self.assertTrue(d1["restauracao"]["geleia_recuperada"])

    def test_grafico_bate_com_asset_byte_a_byte(self):
        asset = (RAIZ / "assets" / "grafico.svg").read_text(encoding="utf-8")
        self.assertEqual(gerar_svg(), asset)

    def test_pagina_despensa_offline(self):
        html = pagina()
        for trecho in ("DESPENSA", "prateleira", "etiqueta", "tampa",
                       "127.0.0.1:4860"):
            self.assertIn(trecho, html)
        self.assertNotIn("http://", html.replace("http://127.0.0.1", ""))
        self.assertNotIn("https://", html)


class TestApi(Base):
    def setUp(self):
        super().setUp()
        self.servidor = criar_servidor(porta=0)
        self.porta = self.servidor.server_address[1]
        self.fio = threading.Thread(target=self.servidor.serve_forever,
                                    daemon=True)
        self.fio.start()

    def tearDown(self):
        self.servidor.shutdown()
        self.servidor.server_close()
        super().tearDown()

    def pedir(self, rota, metodo="GET", corpo=None):
        dados = None if corpo is None else json.dumps(corpo).encode()
        req = urllib.request.Request(
            f"http://127.0.0.1:{self.porta}{rota}", data=dados,
            method=metodo, headers={"Content-Type": "application/json"})
        try:
            with urllib.request.urlopen(req, timeout=5) as resp:
                return resp.status, json.loads(resp.read() or b"{}")
        except urllib.error.HTTPError as exc:
            return exc.code, json.loads(exc.read() or b"{}")

    def test_saude_e_demo(self):
        status, dados = self.pedir("/api/saude")
        self.assertEqual((status, dados["ok"], dados["porta"]), (200, True, 4860))
        status, dados = self.pedir("/api/demo")
        self.assertEqual(status, 200)
        self.assertEqual(dados["snapshots"][1]["bytes_economizados"], 127)

    def test_fluxo_snapshot_verificar_restaurar(self):
        status, m = self.pedir("/api/snapshot", "POST", {
            "origem": str(self.origem), "despensa": str(self.cofre),
            "rotulo": "pela web"})
        self.assertEqual(status, 200)
        status, lista = self.pedir("/api/listar", "POST",
                                   {"despensa": str(self.cofre)})
        self.assertEqual([i["id"] for i in lista], [m["id"]])
        status, v = self.pedir("/api/verificar", "POST",
                               {"despensa": str(self.cofre), "id": m["id"]})
        self.assertTrue(v["integro"])
        status, r = self.pedir("/api/restaurar", "POST", {
            "despensa": str(self.cofre), "id": m["id"],
            "destino": str(self.base / "ensaio")})
        self.assertEqual((status, r["arquivos_restaurados"]), (200, 2))

    def test_erros_400_404_405(self):
        self.assertEqual(self.pedir("/api/snapshot", "POST", {})[0], 400)
        self.assertEqual(self.pedir("/api/scan", "POST",
                                    {"pasta": "/nao/existe/486"})[0], 400)
        self.assertEqual(self.pedir("/api/nada")[0], 404)
        self.assertEqual(self.pedir("/api/demo", "POST", {})[0], 405)
        self.assertEqual(self.pedir("/api/scan")[0], 405)
        self.assertEqual(self.pedir("/api/saude", "DELETE")[0], 405)


if __name__ == "__main__":
    unittest.main()

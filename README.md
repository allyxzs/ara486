![ARA 486 Backup Local em ação](assets/demo.gif)

# ARA 486 · Backup Local

<img src="assets/logo.svg" width="96" align="right" alt="Pote de conserva com tampa de tecido xadrez e etiqueta 486">

**Conserva de hoje, socorro de amanhã.**

Backup **100% local e privado** da família ARA 4xx: ferramentas de dev que
rodam na sua máquina, sem mandar código pra nuvem. O Backup Local guarda
**snapshots incrementais** de uma pasta numa *despensa* sua: cada arquivo é
endereçado pelo hash **SHA-256** do conteúdo, então o que não mudou entre
um snapshot e outro **não é copiado de novo** — só o conteúdo novo entra no
pote. Cada snapshot tem um manifesto (a etiqueta) com caminho, tamanho e
hash de todos os arquivos, dá pra **conferir o lacre** (verificação de
integridade) a qualquer momento e **restaurar para uma pasta de ensaio**,
nunca sobrescrevendo uma pasta não-vazia sem confirmação explícita.

![A despensa: potes etiquetados na prateleira de madeira](assets/print.png)

## Como a despensa guarda

```
<despensa>/
  objetos/ab/abcdef…        conteúdo endereçado pelo SHA-256 (2 hex + hash)
  snapshots/<id>/manifesto.json   etiqueta: arquivos, tamanhos, hashes
```

- **Incremental de verdade:** objeto que já existe na despensa é
  reutilizado; conteúdo repetido em dois arquivos vira um objeto só.
- **Cópia segura:** o objeto é escrito em arquivo temporário, o hash é
  reconferido e só então ele é renomeado — pote nunca fica pela metade,
  e arquivo que muda durante a cópia aborta o snapshot com erro claro.
- **Links simbólicos não são seguidos** (ficam listados como ignorados no
  manifesto), para o backup nunca vazar para fora da origem.
- **A despensa não pode ficar dentro da origem** (o backup tentaria
  guardar a si mesmo) nem a restauração dentro da despensa.
- Sem rede, sem conta, sem telemetria: só Python stdlib e o seu disco.

## Demo

```console
$ ./bin/ara486 demo
ARA 486 BACKUP LOCAL — snapshots incrementais com SHA-256
Conserva de hoje, socorro de amanhã
Origem: projeto de exemplo embutido (pasta temporária de ensaio)

Prateleira da despensa:
[2026-12-14-0900] primeira conserva
    arquivos: 5 (231 bytes) · copiados: 5 objetos (231 bytes) · reutilizados: 0 (0 bytes economizados)
[2026-12-14-1800] depois da feira
    arquivos: 5 (249 bytes) · copiados: 2 objetos (122 bytes) · reutilizados: 3 (127 bytes economizados)

Entre as conservas: novos ['receitas/compota-de-pera.txt'], alterados ['notas.md'], removidos ['receitas/geleia-de-morango.txt'], iguais 3
Lacre da conserva 2026-12-14-1800: íntegro (5/5 arquivos conferidos)
Ensaio de restauração da 2026-12-14-0900: 5 arquivos, 231 bytes, geleia recuperada: sim
Nada saiu desta máquina: objetos e manifestos ficam na despensa local.
```

A demo é determinística (ids, datas e conteúdos fixos; nada de relógio nem
de caminho temporário na saída): a segunda conserva só copiou os 2 objetos
que mudaram/entraram (122 bytes) e reutilizou 3 (127 bytes economizados);
a geleia removida na segunda versão volta no ensaio de restauração da
primeira. Um projetinho para experimentar à mão está em
[`exemplo/projeto`](exemplo/projeto) (3 arquivos, 152 bytes):
`./bin/ara486 scan exemplo/projeto` mostra o inventário com hashes.

## Como rodar

Requer Python 3.10+ (só stdlib, zero dependências).

```console
./bin/ara486 demo [--json]                       # exemplo embutido
./bin/ara486 snapshot <origem> <despensa> [--rotulo "antes da reforma"] [--id ID] [--json]
./bin/ara486 listar <despensa> [--json]          # potes na prateleira
./bin/ara486 verificar <despensa> [id] [--json]  # confere o lacre (sai 1 se rompido)
./bin/ara486 restaurar <despensa> <id> <destino> [--confirmar] [--json]
./bin/ara486 comparar <despensa> <id-a> <id-b> [--json]
./bin/ara486 scan <pasta> [--json]               # inventário com hashes, sem copiar
./bin/ara486 serve                               # despensa web em http://127.0.0.1:4860
./bin/ara486 grafico                             # regenera assets/grafico.svg
./bin/ara486 help
make test                                        # suíte unittest (22 testes)
```

Exemplo de uso real:

```console
$ ./bin/ara486 snapshot exemplo/projeto /tmp/despensa-486 --rotulo "primeira conserva"
Conserva guardada:
[2026-12-14-203015] primeira conserva
    arquivos: 3 (152 bytes) · copiados: 3 objetos (152 bytes) · reutilizados: 0 (0 bytes economizados)
$ ./bin/ara486 verificar /tmp/despensa-486
Lacre íntegro: 2026-12-14-203015 (primeira conserva) — 3/3 arquivos conferidos.
$ ./bin/ara486 restaurar /tmp/despensa-486 2026-12-14-203015 /tmp/ensaio-486
Ensaio pronto: 3 arquivos (152 bytes) em /tmp/ensaio-486
```

(O id sem `--id` é a data/hora local do snapshot; os bytes acima são os
reais do `exemplo/projeto`.)

## Despensa web e API

`serve` sobe **só em 127.0.0.1:4860** uma despensa de verdade: parede
caiada, placa de madeira pendurada por correntes, prateleira com potes de
vidro de tampa de tecido xadrez, barbante e **etiqueta manuscrita** com
rótulo e data de cada snapshot (o nível do pote mostra quanto foi copiado
de novo). Clicar num pote lê a etiqueta no bilhete preso com prendedor;
abaixo, a *receita do backup* (ficha pautada) guarda, lista, confere o
lacre e ensaia a restauração pelos caminhos que você digitar. Página
única, offline, sem CDN nem fontes externas.

| Rota | Método | Resposta |
| --- | --- | --- |
| `/` | GET | a despensa |
| `/api/saude` | GET | `{"ok": true, ...}` |
| `/api/demo` | GET | demo completa em JSON |
| `/api/scan` | POST `{"pasta": "<caminho>"}` | inventário com hashes |
| `/api/snapshot` | POST `{"origem", "despensa", "rotulo"?}` | manifesto do snapshot |
| `/api/listar` | POST `{"despensa"}` | snapshots guardados |
| `/api/verificar` | POST `{"despensa", "id"?}` | laudo do lacre |
| `/api/restaurar` | POST `{"despensa", "id", "destino", "confirmar"?}` | restauração de ensaio |

Erros seguem o padrão da família: 400 (entrada inválida ou operação
recusada, com `{"erro": "..."}`), 404 (rota desconhecida), 405 (método
errado na rota).

## Gráfico

![Bytes copiados × economizados por conserva](assets/grafico.svg)

`assets/grafico.svg` é gerado pelo próprio código (`bin/ara486 grafico`,
a partir da demo) e conferido byte a byte nos testes e no CI.

## Estrutura

```
bin/ara486                lançador executável
src/despensa/core.py      scan, snapshot incremental, verificar, restaurar, comparar, demo
src/despensa/report.py    etiquetas e laudos em texto
src/despensa/web.py       a despensa (HTML/CSS/JS offline)
src/despensa/server.py    servidor 127.0.0.1:4860 e API JSON
src/despensa/grafico.py   gráfico SVG determinístico
src/despensa/cli.py       demo/snapshot/listar/verificar/restaurar/comparar/scan/serve/grafico/help
tests/test_despensa.py    22 testes (hash, incremental, lacre, ensaio, API, gráfico)
tools/make_assets.py      gera logo.svg, demo.gif e print.png via PIL
exemplo/projeto/          projetinho de 3 arquivos para experimentar
assets/                   demo.gif, print.png, grafico.svg, logo.svg
```

## Testes

```console
$ make test
Ran 22 tests in 3.3s
OK
```

Cobrem: SHA-256 conhecido, scan ordenado e sem seguir links, primeiro
snapshot, incremental (só copia o que mudou), deduplicação de conteúdo
repetido, id duplicado/inválido, despensa dentro da origem, lacre íntegro,
objeto corrompido e faltando, restauração de ensaio, recusa de
sobrescrita sem `--confirmar`, recusa de restaurar snapshot corrompido,
comparação entre snapshots, âncoras e determinismo da demo, gráfico byte
a byte, página offline e API 200/400/404/405.

## Limitações honestas

- É backup **local para pasta local**: sem criptografia, sem compressão,
  sem envio para nuvem, sem agendamento embutido (use o cron do sistema
  chamando `snapshot`) e sem poda automática de snapshots antigos —
  objetos órfãos de snapshots apagados à mão não são coletados.
- Permissões, dono, xattrs e datas de modificação **não** são preservados
  no manifesto (conteúdo, caminho e pastas vazias, sim); links simbólicos
  são ignorados, não guardados.
- Arquivos abertos e mudando durante o snapshot podem abortar a cópia
  (o hash reconferido diverge) — rode com a origem quieta.
- Não substitui uma estratégia 3-2-1: a despensa no mesmo disco da origem
  não protege contra a perda do disco. Aponte a despensa para outro disco
  ou mídia removível para valer como backup.

## Licença

MIT © 2026 allyxzs — veja [LICENSE](LICENSE).

# Changelog

## 1.0.0 — 2026-12-14

- Lançamento do ARA 486 Backup Local: snapshots incrementais locais com
  SHA-256 (objetos endereçados pelo hash, manifesto por snapshot),
  verificação de integridade, comparação entre snapshots e restauração
  para pasta de ensaio com confirmação para sobrescrever.
- CLI demo/snapshot/listar/verificar/restaurar/comparar/scan/serve/grafico,
  despensa web em 127.0.0.1:4860 e API JSON. Só stdlib, sem rede.

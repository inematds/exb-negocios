#!/usr/bin/env bash
# Rotina semanal (AL5): roda a reposição e o revisor e deixa o resumo em rotinas/reposicao.log.
# Não chama IA e não envia nada: o dono lê o log e o rascunho em saida/.
set -uo pipefail
cd "$(dirname "$0")/.."
hoje=$(date +%F)
{
  echo "== $hoje"
  python3 reposicao.py --data "$hoje"
  python3 revisor.py "saida/$hoje-reposicao.csv" || echo "ATENÇÃO: o revisor achou divergência; não use o rascunho."
} >> rotinas/reposicao.log 2>&1

#!/usr/bin/env bash
# Rotina diária do repositório da Reforma Tributária.
#
#   1. (se houver remoto) traz a versão mais recente do repositório
#   2. procura atos novos fora do catálogo (CGIBS, Receita, Senado, "vide" da Câmara) -> scripts/novidades.json
#   3. baixa de novo todo o catálogo; só regrava textos que mudaram de verdade
#   4. se algo mudou, regenera os pacotes (skill e leitura) em dist/
#   5. mostra o resumo do que mudou (o commit é feito em seguida, por quem roda a rotina)
#
# Uso: bash scripts/rotina_diaria.sh
set -uo pipefail
cd "$(dirname "$0")/.."
HOJE=$(date +%F)
mkdir -p dist
LOG="dist/rotina-$HOJE.log"
: > "$LOG"

if git remote get-url origin >/dev/null 2>&1; then
  echo "== git pull" | tee -a "$LOG"
  git pull --ff-only 2>&1 | tee -a "$LOG" || echo "(aviso: git pull falhou; seguindo com a cópia local)" | tee -a "$LOG"
fi

echo "== Descoberta de atos novos ($HOJE)" | tee -a "$LOG"
python3 -I scripts/atualizar.py --descobrir 2>&1 | tee -a "$LOG"

echo "== Atualização do catálogo" | tee -a "$LOG"
python3 -I -u scripts/atualizar.py > dist/atualizar-$HOJE.log 2>&1
STATUS=$?
grep -E "NOVO/ALTERADO|FALHA|falhas|alterado:" "dist/atualizar-$HOJE.log" | tee -a "$LOG"

MUDOU=$(git status --porcelain -- legislacao scripts/catalogo.json INDICE.md SUMARIO.md | wc -l)
if [ "$MUDOU" -gt 0 ]; then
  echo "== Regenerando pacotes (skill e leitura)" | tee -a "$LOG"
  bash scripts/empacotar_skill.sh 2>&1 | tee -a "$LOG"
  python3 -I scripts/gerar_pacote_leitura.py 2>&1 | tail -3 | tee -a "$LOG"
fi

echo "== Resumo" | tee -a "$LOG"
echo "arquivos alterados no repositório: $(git status --porcelain | wc -l)" | tee -a "$LOG"
git status --short -- legislacao scripts INDICE.md SUMARIO.md | head -80 | tee -a "$LOG"
python3 -I -c "import json;d=json.load(open('scripts/novidades.json',encoding='utf-8'));print('novidades fora do catálogo:',d['total'])" | tee -a "$LOG"
[ "$STATUS" -ne 0 ] && echo "ATENÇÃO: houve falhas de download (ver dist/atualizar-$HOJE.log)" | tee -a "$LOG"
exit 0

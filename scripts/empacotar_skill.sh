#!/usr/bin/env bash
# Gera dist/reforma-tributaria-skill.zip para instalar como Skill no claude.ai
# (pasta reforma-tributaria/ com SKILL.md, INDICE.md, SUMARIO.md e legislacao/).
set -euo pipefail
cd "$(dirname "$0")/.."
rm -rf dist/pacote && mkdir -p dist/pacote/reforma-tributaria
cp .claude/skills/reforma-tributaria/SKILL.md INDICE.md SUMARIO.md dist/pacote/reforma-tributaria/
cp -r legislacao dist/pacote/reforma-tributaria/
rm -f dist/reforma-tributaria-skill.zip
(cd dist/pacote && zip -qr ../reforma-tributaria-skill.zip reforma-tributaria)
rm -rf dist/pacote
ls -lh dist/reforma-tributaria-skill.zip

#!/usr/bin/env bash
set -euo pipefail
if [[ "${1:-}" != "--budget-verifie" ]]; then
  echo 'STOP : vérifier le quota et le blocage des dépenses Codespaces à 0, puis relancer avec --budget-verifie.' >&2
  exit 2
fi
HERE="$(cd "$(dirname "$0")" && pwd)"
ROOT="${FAFA_WORKDIR:-$HOME/fafa-workspace}"
mkdir -p "$ROOT"
if [[ ! -d "$ROOT/cutforge/.git" ]]; then
  git clone --depth 1 https://github.com/indranilbanerjee/cutforge.git "$ROOT/cutforge"
fi
printf 'CutForge commit : '; git -C "$ROOT/cutforge" rev-parse HEAD
command -v ffmpeg >/dev/null
command -v ffprobe >/dev/null
node -e 'if (+process.versions.node.split(".")[0] < 22) process.exit(1)'
python3 -m venv "$ROOT/.venv"
source "$ROOT/.venv/bin/activate"
if [[ ! -e "$ROOT/projet-fafa/config.json" ]]; then
  python "$ROOT/cutforge/engine/new_project.py" "$ROOT/projet-fafa" --title 'Les recettes de Fafa' --format vertical --lang fr-FR --budget 0 --target-minutes 1.1667
fi
cd "$ROOT/projet-fafa"
cp -n "$HERE/AGENTS.md" . || true
npm install --no-audit --no-fund
python tools/install_deps.py --install --groups core
python tools/setup_local.py
printf '\nProjet : %s\n' "$ROOT/projet-fafa"
printf 'Aucune clé API configurée. Aucune génération payante lancée.\n'

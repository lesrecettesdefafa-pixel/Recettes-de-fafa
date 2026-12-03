#!/usr/bin/env bash
set -euo pipefail
if [[ "${1:-}" != "--budget-verifie" ]]; then
  echo 'STOP : vérifier le quota et le blocage des dépenses Codespaces à 0, puis relancer avec --budget-verifie.' >&2
  exit 2
fi
HERE="$(cd "$(dirname "$0")" && pwd)"
ROOT="${FAFA_WORKDIR:-$HOME/fafa-workspace}"
command -v ffmpeg >/dev/null
command -v ffprobe >/dev/null
command -v python3 >/dev/null
node -e 'if (+process.versions.node.split(".")[0] < 22) process.exit(1)'
PIN=2776442fd048ff65dd5edddc2a620209cdca6ee3
mkdir -p "$ROOT"
if [[ ! -e "$ROOT/cutforge" ]]; then
  git init -q "$ROOT/cutforge"
  git -C "$ROOT/cutforge" remote add origin https://github.com/indranilbanerjee/cutforge.git
  git -C "$ROOT/cutforge" fetch --depth 1 origin "$PIN"
  git -C "$ROOT/cutforge" checkout --detach "$PIN"
fi
ACTUAL="$(git -C "$ROOT/cutforge" rev-parse HEAD)"
if [[ "$ACTUAL" != "$PIN" ]]; then
  echo "Version CutForge différente : aucune mise à jour ni écrasement automatique." >&2
  exit 2
fi
printf 'CutForge commit : %s\n' "$ACTUAL"
python3 -m venv "$ROOT/.venv"
source "$ROOT/.venv/bin/activate"
if [[ ! -e "$ROOT/projet-fafa/config.json" ]]; then
  python "$ROOT/cutforge/engine/new_project.py" "$ROOT/projet-fafa" --title 'Les recettes de Fafa' --format vertical --lang fr-FR --budget 0 --target-minutes 1.1667
fi
cd "$ROOT/projet-fafa"
cp "$HERE/AGENTS.md" FAFA-RULES.md
if ! grep -Fq 'FAFA-RULES.md' AGENTS.md 2>/dev/null; then
  printf '\n## Profil Les recettes de Fafa\nAppliquer les consignes complémentaires de FAFA-RULES.md.\n' >> AGENTS.md
fi
npm install --no-audit --no-fund
python tools/install_deps.py --install --groups core
python tools/setup_local.py
printf '\nProjet : %s\n' "$ROOT/projet-fafa"
printf 'Aucune clé API configurée. Aucune génération payante lancée.\n'

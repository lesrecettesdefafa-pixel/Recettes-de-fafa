#!/usr/bin/env bash
set -euo pipefail
# CPU-only setup; no external generation, no API key, no GPU rental.
root="${OPENMONTAGE_DIR:-$HOME/.local/share/fafa/OpenMontage}"
mkdir -p "$(dirname "$root")"
if [ ! -d "$root/.git" ]; then
  git clone https://github.com/calesthio/OpenMontage.git "$root"
fi
cd "$root"
python3 -c 'import sys; assert sys.version_info >= (3,10), "Python 3.10+ requis"'
node -e 'const [a,b,c]=process.versions.node.split(".").map(Number); if(!((a===22&&(b>23||b===23&&c>=4))||(a===24&&(b>22||b===22&&c>=1))||(a===26&&(b>12||b===12&&c>=1)))) throw Error("Node compatible requis selon README OpenMontage")'
command -v ffmpeg >/dev/null || { echo "FFmpeg manquant"; exit 1; }
make setup
make preflight
printf '\nInstallation CPU et inventaire termines. Aucune generation video lancee.\n'
printf 'Projet OpenMontage : %s\n' "$root"

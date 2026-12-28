#!/usr/bin/env bash
# Prépare un dossier d'application Home Assistant avec le code de ce dossier de travail, pour l'essayer sans rien publier.
#   bash homeassistant/local_build.sh DOSSIER VERSION
# Copiez ensuite DOSSIER dans /local_apps/flightdisplay de Home Assistant, puis « Rechercher des mises à jour » dans la boutique.
# Seuls les fichiers suivis par git sont copiés : jamais config.ini ni une carte personnelle.
set -euo pipefail
out="${1:?dossier de sortie}"; ver="${2:?version}"
root="$(cd "$(dirname "$0")/.." && pwd)"
[ ! -e "$out" ] || { echo "$out existe déjà" >&2; exit 1; }
mkdir -p "$out/app"
cd "$root"
for f in config.yaml Dockerfile requirements.txt README.md DOCS.md CHANGELOG.md icon.png logo.png; do cp "homeassistant/$f" "$out/"; done
git ls-files --cached --others --exclude-standard -- . ':!docs' ':!homeassistant' ':!repository.yaml' | tar -cf - -T - | tar -xf - -C "$out/app"
sed -i "s/^version: .*/version: \"$ver\"/" "$out/config.yaml"
find "$out" -type f \( -name '*.py' -o -name '*.yaml' -o -name '*.txt' -o -name '*.html' -o -name '*.json' -o -name '*.example' -o -name Dockerfile -o -name '*.md' \) -exec sed -i 's/\r$//' {} +
echo "Application $ver prête dans $out"

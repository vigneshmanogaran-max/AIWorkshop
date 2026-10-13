#!/bin/bash
# Publishes changes to the live lab. Run from this folder:
#     bash update.sh
# Rebuilds from source/ (if Python 3 is available), uploads, and updates the existing
# deployment, so the student link stays the same. Progress in the Sheet is untouched.
set -euo pipefail
cd "$(dirname "$0")"
CLASP="${CLASP:-npx -y @google/clasp@2.4.2}"
APP=apps-script
bold() { printf "\n\033[1m%s\033[0m\n" "$1"; }
die() { printf "\n\033[31m%s\033[0m\n" "$1"; exit 1; }
[ -f .clasp.json ] && [ -f .deployment-id ] || die "Not live yet. Run  bash golive.sh  first."

if [ -f source/build.py ] && command -v python3 >/dev/null; then
  bold "Building from source/"
  python3 source/build.py
  for f in Index.html Dashboard.html Code.gs Catalog.gs Solutions.gs appsscript.json; do cp "source/dist/apps-script/$f" "$APP/$f"; done
else
  bold "Skipping the build (no source/build.py or no Python 3): uploading apps-script/ as it is"
fi

bold "Uploading"
$CLASP push -f

bold "Updating the live deployment"
DEP=$(cat .deployment-id)
$CLASP deploy --deploymentId "$DEP" --description "update $(date '+%Y-%m-%d %H:%M')"
bold "Done. Students get the new version when they reload the lab."
cat LAB-LINKS.txt 2>/dev/null || true

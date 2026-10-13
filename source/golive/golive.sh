#!/bin/bash
# Puts the AI Workshop Lab live on Google Apps Script. Run ONCE, from this folder:
#     bash golive.sh
# It signs you in to Google, creates the progress Sheet and the Apps Script project,
# uploads the lab, and deploys it as a web app for everyone at Kalvium.
# For later changes, use update.sh instead.
set -euo pipefail
cd "$(dirname "$0")"
CLASP="${CLASP:-npx -y @google/clasp@2.4.2}"
APP=apps-script
DOMAIN=kalvium.com
bold() { printf "\n\033[1m%s\033[0m\n" "$1"; }
die() { printf "\n\033[31m%s\033[0m\n" "$1"; exit 1; }

command -v node >/dev/null || die "Node.js is needed. Install the LTS version from https://nodejs.org, then run this again."
[ -f .deployment-id ] && die "The lab is already live. To publish changes, run:  bash update.sh"
[ -f "$APP/Index.html" ] && [ -f "$APP/Code.gs" ] || die "The apps-script folder is incomplete. Ask Claude to rebuild it."
# Some clasp versions save their link file inside apps-script/: keep it in this folder instead.
[ -f "$APP/.clasp.json" ] && [ ! -f .clasp.json ] && mv "$APP/.clasp.json" .clasp.json

if [ -f .clasp.json ]; then
  bold "Picking up where the last run stopped: the Sheet and the project already exist (steps 1–3 done)"
else
bold "Step 1 of 5 · Turn on the Apps Script API"
echo "Open https://script.google.com/home/usersettings (signed in as your Kalvium account)"
echo "and switch 'Google Apps Script API' ON. You only do this once."
read -r -p "Press Enter when it's on… " _

bold "Step 2 of 5 · Sign in to Google"
echo "A browser tab opens. Choose your kalvium.com account and click Allow."
$CLASP logout >/dev/null 2>&1 || true
$CLASP login

bold "Step 3 of 5 · Create the progress Sheet and the script project"
cp "$APP/appsscript.json" /tmp/lab-appsscript.json
$CLASP create --type sheets --title "AI Workshop Lab" --rootDir "$APP"
# clasp brings down a default manifest and an empty script: put ours back.
cp /tmp/lab-appsscript.json "$APP/appsscript.json"
rm -f "$APP"/*.js
[ -f "$APP/.clasp.json" ] && mv "$APP/.clasp.json" .clasp.json
[ -f .clasp.json ] || die "clasp didn't save the project link (.clasp.json). Send Claude the output above."
fi
SHEET_ID=$(node -e 'const c=require("./.clasp.json"); process.stdout.write((c.parentId||[])[0]||"")')
[ -n "$SHEET_ID" ] || die "The Sheet was not created. Run:  rm .clasp.json  and try again."
# Config.gs tells the server which Sheet to use and which campuses to start with.
node -e '
const fs = require("fs");
const lines = fs.existsSync("campuses.txt") ? fs.readFileSync("campuses.txt", "utf8").split(/\r?\n/) : [];
const campuses = lines.map((l) => l.trim()).filter((l) => l && !l.startsWith("#"));
fs.writeFileSync(process.argv[2], "// Written by golive.sh. Do not edit by hand.\nvar SHEET_ID_DEFAULT = " + JSON.stringify(process.argv[1]) +
  ";\nvar CAMPUSES_SEED = " + JSON.stringify(campuses, null, 1) + ";\n");
console.log("Campuses from campuses.txt: " + (campuses.length || "none (add them in the Sheet later)"));
' "$SHEET_ID" "$APP/Config.gs"

bold "Step 4 of 5 · Upload the lab"
$CLASP push -f

bold "Step 5 of 5 · Deploy it for everyone at Kalvium"
OUT=$($CLASP deploy --description "v1" 2>&1) || { echo "$OUT"; die "Deploy failed."; }
echo "$OUT"
DEP=$(printf "%s" "$OUT" | grep -o 'AKfyc[A-Za-z0-9_-]*' | head -1)
[ -n "$DEP" ] || die "Couldn't read the deployment ID from the output above."
echo "$DEP" > .deployment-id
URL="https://script.google.com/a/macros/$DOMAIN/s/$DEP/exec"
printf "Student link: %s\nProgress Sheet: https://docs.google.com/spreadsheets/d/%s/edit\n" "$URL" "$SHEET_ID" > LAB-LINKS.txt

bold "Done. The lab is live."
cat LAB-LINKS.txt
cat <<MSG

One last thing, once: open the student link yourself (it's opening now).
If Google says "Authorization required", click Review permissions → your Kalvium account → Allow.
After that, students can use the link. The links are saved in LAB-LINKS.txt.
MSG
[ "$(uname)" = Darwin ] && open "$URL" || true

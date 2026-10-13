#!/bin/bash
# Build, package and stage the deliverables for committing to the user's folder.
set -e
cd /home/claude/lab
python3 build.py >/dev/null
O=/mnt/user-data/outputs/lab; rm -rf $O; mkdir -p $O/apps-script
cp dist/workshop.html STATUS.md $O/
cp dist/README.md $O/ 2>/dev/null || true
cp DEPLOY.md golive/golive.sh golive/update.sh golive/campuses.txt $O/
cp dist/apps-script/Index.html dist/apps-script/Dashboard.html dist/apps-script/*.gs dist/apps-script/appsscript.json $O/apps-script/
rm -f /tmp/source.zip
zip -qr /tmp/source.zip py units web notes server golive hosting-test build.py tools_catalog.js commit.sh STATUS.md DEPLOY.md test_checks.py test/*.js test/package.json -x "*/__pycache__/*"
cp /tmp/source.zip $O/source.zip
ls -la $O $O/apps-script

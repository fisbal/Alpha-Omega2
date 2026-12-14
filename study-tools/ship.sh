#!/bin/bash
# usage: ship.sh "<Book>" "<first key>" "<last key>" "<commit message>"
set -e
cd /home/claude
python3 tools/build.py | tail -8
python3 tools/regress.py "$2" "$3" 2>&1 | grep -E "^chapters|^errors|^\{" | cut -c1-330
node -e "const s=require('fs').readFileSync('/home/claude/ao/app/index.html','utf8');const a=s.indexOf('<script>',250000),b=s.indexOf('</script>',a);require('fs').writeFileSync('/tmp/main.js',s.slice(a+8,b))"
node --check /tmp/main.js && echo SYNTAX_OK
cd ao
mkdir -p "study-tools/commentary/$1"
cp ../commentary/"$1"/*.txt "study-tools/commentary/$1/"
cp ../tools/*.py ../tools/ship.sh study-tools/
n=$(grep -o 'alpha-omega-v[0-9]*' app/sw.js | head -1 | grep -o '[0-9]*$'); sed -i "s/alpha-omega-v$n/alpha-omega-v$((n+1))/" app/sw.js
git add -A && git -c user.name="Claude" -c user.email="noreply@anthropic.com" commit -q -m "$4"
git -c push.negotiate=true push origin HEAD:main 2>&1 | tail -1

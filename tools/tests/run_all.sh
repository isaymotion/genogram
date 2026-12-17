#!/bin/bash
# Runs every Genogram test on a store checkout. Usage, from the folder that holds genogram, genogram-dt,
# genogram-store and case-psychinterview (see HANDOFF.md section 5):  bash genogram-dt/tools/tests/run_all.sh genogram-store
# A clean result: t_features 34 of 35 (known wrong check), everything else all passed, regress IDENTICAL / 0 of 300,
# "In step", both store wording checks passed, t_native 11 of 11, t_190 33 of 33, t_191 9 of 9 (with GENO_REVIEW_CODE set).
BASE=$(cd "$(dirname "$0")/../../.." && pwd); APP=$(cd "$1" && pwd)
T=$BASE/genogram-dt/tools/tests; P=$BASE/case-psychinterview; export GENO_QA=/tmp/geno-qa-$(basename "$APP")
cd "$APP"
for t in t_features t_psych t_tagalog t_couples t_samples t_150 t_160 t_170 t_181; do
  case $t in t_psych) a="$P";; t_couples|t_150|t_160|t_170) a="$PWD $P";; *) a="$PWD";; esac
  echo "== $t"; timeout 600 python3 -I $T/$t.py $a 2>&1 | tail -3
done
echo "== check_tagalog"; node $T/check_tagalog.js "$PWD" 2>&1 | tail -3
echo "== t_app"; python3 $T/t_app.py "$PWD" /tmp/geno-out-$(basename "$APP") 2>&1 | tail -3
git -C "$BASE/genogram" show origin/store:js/genogram-engine.js > /tmp/old-engine.js   # or the last release tag
echo "== regress"; node $T/regress.js /tmp/old-engine.js js/genogram-engine.js 2>&1 | tail -2
node $T/regress_random.js /tmp/old-engine.js js/genogram-engine.js 2>&1 | tail -2
echo "== sync"; python3 $BASE/genogram-dt/tools/sync_engine.py $P --check 2>&1 | tail -2
echo "== native"; cd native && npm ci --silent >/dev/null 2>&1
W=$(mktemp -d); node build-web.js android && cp -r www "$W/android" && node build-web.js ios && cp -r www "$W/ios"
python3 -I $T/t_native.py "$PWD/www" 2>&1 | tail -3
echo "== t_190 (Genogram Plus: android free + Plus, ios all open)"; timeout 600 python3 -I $T/t_190.py "$W/android" "$W/ios" 2>&1 | tail -3
echo "== t_191 (review code)"; timeout 600 python3 -I $T/t_191.py "$W/android" "$W/ios" 2>&1 | tail -3

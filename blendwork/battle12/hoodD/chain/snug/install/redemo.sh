set -eu
cd /home/claude/native12; N=/home/claude/deliver195/native12; export PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=2
ulimit -s unlimited
[ "$(cat $N/latest.txt)" = credna-snug-aaew_pp6 ]
PYTHONMALLOC=malloc python3 -B -c "
import gc,sys,runpy;gc.disable();sys.path.insert(0,'.')
import jobintro_maps;keep={m:jobintro_maps.STANDFIX.pop(m) for m in jobintro_maps.CAMFIX}
sys.argv=['stage_demo_standfix.py','credna-snug-aaew_pp6','jobintro-uti17_83'];runpy.run_path('stage_demo_standfix.py',run_name='__main__')" 2>&1 | tail -2
J=$(cat $N/latest.txt); echo standfix stage $J
python3 -B stage_demo_ground.py $J | tail -2
D=$(cat $N/latest.txt); echo demo stage $D
PYTHONMALLOC=malloc taskset -c 2,3 python3 -B -c "import gc,sys,runpy;gc.disable();sys.argv=['relocate.py'];runpy.run_path('relocate.py',run_name='__main__')" 2>&1 | tail -2
PYTHONMALLOC=malloc python3 -B -c "import gc,sys,runpy;gc.disable();sys.argv=['stage_demo_ground.py','table','$D'];runpy.run_path('stage_demo_ground.py',run_name='__main__')" 2>&1 | tail -2
cd $N
for f in $D/Candidates/*; do cmp "$f" "demoground-g384vxbi/Candidates/$(basename "$f")" || echo DIFF $f; done; echo candidates compared with demoground-g384vxbi
diff <(cd $D/Mods && find . -type f | sort | xargs sha256sum) <(cd demoground-g384vxbi/Mods && find . -type f | sort | xargs sha256sum) | grep '^[<>]' | cut -c1-90
for c in extra-words.csv relocations.csv coverage.csv; do cmp $c credna-snug/set-aside-demo/$c && echo "$c = demoground ledger"; done
cmp romfs.csv credna-snug/set-aside-demo/romfs.csv || diff <(sed 's/\r//' romfs.csv) <(sed 's/\r//' credna-snug/set-aside-demo/romfs.csv) | cut -c1-160

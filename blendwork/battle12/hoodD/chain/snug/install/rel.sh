set -eu
cd /home/claude/deliver195/native12; S=credna-snug/set-aside-demo
[ "$(cat latest.txt)" = credna-snug-aaew_pp6 ]
[ -e $S/extra-words.csv ] || cp -p extra-words.csv relocations.csv coverage.csv $S/
cd /home/claude/native12; ulimit -s unlimited
PYTHONMALLOC=malloc taskset -c 2,3 python3 -B -c "
import gc,sys,runpy,importlib.util;gc.disable();sys.path.insert(0,'.')
s=importlib.util.spec_from_file_location('jobintro','/home/claude/deliver195/native12/jobintro/jobintro.before_ground.py');m=importlib.util.module_from_spec(s);sys.modules['jobintro']=m;s.loader.exec_module(m)
assert not hasattr(m,'GROUND')
sys.argv=['relocate.py'];runpy.run_path('relocate.py',run_name='__main__')" 2>&1 | tail -4
cd /home/claude/deliver195/native12
for f in credna-snug-aaew_pp6/Candidates/*; do cmp "$f" "battle12-preview-85_k2f3i/Candidates/$(basename "$f")" || echo DIFF $f; done; echo candidates compared
cmp credna-snug-aaew_pp6/Candidates/Mods.ips.disabled credna-snug-aaew_pp6/Mods/exefs/*.ips 2>/dev/null && echo enabled IPS same || ls credna-snug-aaew_pp6/Mods/exefs/

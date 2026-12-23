set -eu
cd /home/claude
B=deliver195/native12/battle12
export PYTHONPATH=/home/claude/native12:/home/claude/blendwork:/home/claude/deliver195/native12/battle12/credna-review OPENBLAS_NUM_THREADS=1 PYTHONMALLOC=malloc
blender -b -t 6 --factory-startup --disable-autoexec --python-exit-code 1 -P blendwork/battle12/export_game.py -- "$B" --credna 2>&1 | tail -15
cat > /tmp/packx06.py <<'PY'
from battle_fit12 import *
atlas('x06','414a')
pack('x06','414a')
check('x06',bindings()[2])
PY
taskset -c 3 python3 -Bu /tmp/packx06.py 2>&1 | tail -15

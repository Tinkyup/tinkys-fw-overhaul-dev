#!/usr/bin/env bash
# Rebuild the rejected waist study without changing a stage or the live models.
set -euo pipefail
cd "$(dirname "$0")/.."
root=$PWD
study=$(mktemp -d "$root/deliver195/native12/kalla-study-XXXXXXXX")
echo "Study directory $study"
cp native12/{armour,divine}.py "$study/"
patch --batch --fuzz=0 -p2 -d "$study" < blendwork/kalla_waist.patch
(
    cd "$study"
    PYTHONPATH="$root/native12" python3 -B - <<'PY'
from divine import armour, atlas, mv, path, read, work, zstandard
from pathlib import Path

assert Path(armour.__file__).parent == Path.cwd()
mods = work / (work / 'latest.txt').read_text().strip() / 'Mods'
personal = read(mods, path('007', 'bfres'))
donor = read(mods, path('419a', 'bfres'))
model = atlas(armour.combine('x07', personal, donor), donor, 'x07', 'CD_007')
mv.rename(model, b'CD_007', b'CD_x07')
Path('CD_x07.bfres.zst').write_bytes(zstandard.ZstdCompressor(level=3).compress(model))
PY
)
model="$study/CD_x07.bfres.zst"
sha256sum "$model"
LD_LIBRARY_PATH="$root/deliver195/arm-test/root/usr/lib/x86_64-linux-gnu${LD_LIBRARY_PATH:+:$LD_LIBRARY_PATH}" \
    python3 -B native12/test_battle.py --kalla-model "$model"
pids=()
export OPENBLAS_NUM_THREADS=1
for mode in idle extended stress; do
    flags=()
    if [[ $mode != idle ]]; then flags+=("--$mode"); fi
    blender -b -t 3 --python-exit-code 1 --python blendwork/check_kalla.py -- \
        "$model" "${flags[@]}" > "$study/$mode.check" 2>&1 &
    pids+=("$!")
done
status=0
for pid in "${pids[@]}"; do wait "$pid" || status=1; done
tail -n 12 "$study"/*.check
exit "$status"

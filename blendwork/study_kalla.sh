#!/usr/bin/env bash
# Rebuild the first waist study or the three subsequent fits without staging.
set -euo pipefail
cd "$(dirname "$0")/.."
root=$PWD
mode=${1:-waist}
[[ $mode == waist || $mode == --all ]] || { echo "Usage: bash $0 [--all]" >&2; exit 2; }
study=$(mktemp -d "$root/deliver195/native12/kalla-study-XXXXXXXX")
echo "Study directory $study"
cp native12/{armour,divine}.py "$study/"
patch --batch --fuzz=0 -p2 -d "$study" < blendwork/kalla_waist.patch
if [[ $mode == --all ]]; then
    patch --batch --fuzz=0 -p2 -d "$study" < blendwork/battle_fit.patch
fi
(
    cd "$study"
    PYTHONPATH="$root/native12" python3 -B - "$mode" <<'PY'
from divine import armour, atlas, mv, path, read, work, zstandard, looks
from pathlib import Path
import sys

assert Path(armour.__file__).parent == Path.cwd()
mods = work / (work / 'latest.txt').read_text().strip() / 'Mods'
for key,source,*_ in looks:
    if key!='x07' and sys.argv[1]!='--all': continue
    orig='0'+key[1:]
    personal=read(mods,path(orig,'bfres'))
    donor=read(mods,path(source,'bfres'))
    model=atlas(armour.combine(key,personal,donor),donor,key,'CD_'+orig)
    mv.rename(model,('CD_'+orig).encode(),('CD_'+key).encode())
    Path(f'CD_{key}.bfres.zst').write_bytes(zstandard.ZstdCompressor(level=3).compress(model))
PY
)
model="$study/CD_x07.bfres.zst"
sha256sum "$study"/*.bfres.zst
validation=(--kalla-model "$model")
if [[ $mode == --all ]]; then validation=(--models "$study"); fi
LD_LIBRARY_PATH="$root/deliver195/arm-test/root/usr/lib/x86_64-linux-gnu${LD_LIBRARY_PATH:+:$LD_LIBRARY_PATH}" \
    python3 -B native12/test_battle.py "${validation[@]}"
pids=()
export OPENBLAS_NUM_THREADS=1
if [[ $mode == --all ]]; then
    python3 -B blendwork/check_mars_palette.py "$study/CD_x04.bfres.zst"
    python3 -B blendwork/check_kalla_palette.py "$model"
    blender -b -t 3 --python-exit-code 1 --python blendwork/check_outfit_details.py -- \
        "$study" > "$study/details.check" 2>&1 &
    pids+=("$!")
    blender -b -t 3 --python-exit-code 1 --python blendwork/check_mantles.py -- \
        "$study" > "$study/mantles.check" 2>&1 &
    pids+=("$!")
fi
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

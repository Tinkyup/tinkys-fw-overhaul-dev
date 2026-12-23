cd /home/claude/deliver195/native12/credna-hood/blender
mkdir -p sw3
for d in 0 0.01 0.02 0.03 0.04 0.05 0.06 0.08 0.10; do echo "DZ=$d OUT=sw3/d$d TARGET=0.0055 MIN=0.003 SW=20 blender -b p8.blend --python chain3.py > sw3/d$d.log 2>&1"; done | xargs -P 3 -I{} bash -c '{}'
echo SWDONE

cd /home/claude/deliver195/native12/credna-hood/blender
for B in 8 9; do
mkdir -p gap$B; : > gap$B/jobs.txt
for c in $(ls clips/*.npz | xargs -n1 basename | sed 's/.npz//'); do
  echo "CLIP=$c EVERY=4 RAYLEN=0.02 blender -b p$B.blend --python chaingap.py 2>&1 | grep ^GAP" >> gap$B/jobs.txt
done
xargs -P 4 -I{} bash -c "{}" < gap$B/jobs.txt > gap$B/summary3.log
done
echo GAP3DONE

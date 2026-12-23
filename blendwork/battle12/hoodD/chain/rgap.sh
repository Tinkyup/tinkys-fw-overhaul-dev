cd /home/claude/deliver195/native12/credna-hood/blender
mkdir -p gap8; : > gap8/jobs.txt
for c in $(ls clips/*.npz | xargs -n1 basename | sed 's/.npz//'); do
  echo "CLIP=$c EVERY=2 blender -b p8.blend --python chaingap.py 2>&1 | grep ^GAP" >> gap8/jobs.txt
done
xargs -P 4 -I{} bash -c "{}" < gap8/jobs.txt > gap8/summary.log
wc -l gap8/summary.log; sort -k7 -g gap8/summary.log | tail -3

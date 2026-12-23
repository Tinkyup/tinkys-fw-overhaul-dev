cd /home/claude/deliver195/native12/credna-hood/blender
for B in 9 12; do
mkdir -p sink$B; : > sink$B/jobs.txt
for c in $(ls clips/*.npz | xargs -n1 basename | sed 's/.npz//'); do
  echo "CLIP=$c EVERY=6 blender -b p$B.blend --python chainsink.py 2>&1 | grep ^SINK" >> sink$B/jobs.txt
done
done
cat sink9/jobs.txt sink12/jobs.txt | xargs -P 4 -I{} bash -c "{}" > sinkall.log
echo SINKDONE

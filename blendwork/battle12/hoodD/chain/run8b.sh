cd /home/claude/deliver195/native12/credna-hood/blender
mkdir -p ly_8; : > ly_8/jobs.txt
for c in rest $(ls clips/*.npz | xargs -n1 basename | sed 's/.npz//'); do
  echo "CLIP=$c OUTJ=ly_8 HOODS=new EVERY=4 blender -b p8.blend --python layer.py 2>&1 | grep ^LY" >> ly_8/jobs.txt
done
xargs -P 3 -I{} bash -c "{}" < ly_8/jobs.txt > ly_8/summary.log
echo L8DONE

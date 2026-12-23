set -e
cd /home/claude; N=deliver195/native12; K=$N/credna-up/install; ST=credna-chainsym-5qkb5r_3; export PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=2
[ "$(cat $N/latest.txt)" = credna-plate-y756qw4p ] || { echo "live moved: $(cat $N/latest.txt)"; exit 1; }
[ "$(sha256sum < $N/manifest.csv | cut -c1-8)" = aa2cec96 ] || { echo "manifest changed"; exit 1; }
cp $N/$ST/preview-romfs.csv $N/romfs.csv; echo $ST > $N/latest.txt
set +e
python3 -B $K/pkg.py > $K/package.log 2>&1; echo package exit $?; tail -3 $K/package.log
python3 -B native12/update.py $N/$ST/before-manifest.csv > $K/dry.log 2>&1; echo dry exit $?; cat $K/dry.log
sha256sum $N/manifest.csv "$N/$ST/Tinkys FW Overhaul 1.2 WIP.zip"

cd /home/claude; N=deliver195/native12; K=$N/credna-snug; export PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=2
ST=$(cat $N/latest.txt); echo stage $ST
python3 -B $K/pkgdemo.py > $K/package-demo.log 2>&1; echo package exit $?; tail -3 $K/package.log
python3 -B native12/update.py $N/$ST/before-manifest.csv > $K/dry-demo.log 2>&1; echo dry exit $?; cat $K/dry-demo.log

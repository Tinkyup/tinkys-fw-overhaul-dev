cd /home/claude; N=deliver195/native12; K=$N/credna-snug; export PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=2
ST=$(cat $N/latest.txt); echo stage $ST
python3 -B $K/pkg.py > $K/package.log 2>&1; echo package exit $?; tail -3 $K/package.log
python3 -B native12/update.py $N/$ST/before-manifest.csv > $K/dry.log 2>&1; echo dry exit $?; cat $K/dry.log
sha256sum $N/manifest.csv; cmp $N/$ST/before-manifest.csv $N/jobintro-uti17_83/before-manifest.csv && echo before-manifest is the live 407f766e one

cd /home/claude/native12; export PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=2
sha256sum ../deliver195/native12/latest.txt ../deliver195/native12/romfs.csv ../deliver195/native12/manifest.csv
python3 -B stage_credna_chainup.py credna-plate-y756qw4p credna-chainsym; echo exit $?
sha256sum ../deliver195/native12/latest.txt ../deliver195/native12/romfs.csv ../deliver195/native12/manifest.csv

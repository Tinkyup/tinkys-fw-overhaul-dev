cd /home/claude/native12; N=/home/claude/deliver195/native12; D=$(cat $N/latest.txt); echo $D
export PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=2 LD_LIBRARY_PATH=/home/claude/deliver195/arm-test/root/usr/lib/x86_64-linux-gnu
P=$(ls -d /home/claude/deliver195/arm-test/root/usr/lib/python3/dist-packages 2>/dev/null); export PYTHONPATH=$P
ulimit -s unlimited
PYTHONMALLOC=malloc python3 -B -c "import gc,sys,runpy;gc.disable();sys.argv=['test_jobintro.py'];runpy.run_path('test_jobintro.py',run_name='__main__')" > $N/$D/test_jobintro.log 2>&1; echo test exit $?; tail -4 $N/$D/test_jobintro.log | cut -c1-250
/mnt/c/Windows/System32/tasklist.exe /FO CSV /NH | grep -i obelisk

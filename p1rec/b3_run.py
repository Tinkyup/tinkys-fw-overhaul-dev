import glob, subprocess, os, sys
fs = [f for f in sorted(glob.glob('b3_saves/*')) if os.path.isfile(f) and os.path.basename(f) != 'Global']
lo, hi = int(sys.argv[1]), int(sys.argv[2])
for f in fs[lo:hi]:
    for cmd in (['python3', 'b3_save.py', f], ['python3', 'add_met_flags.py', f]):
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=400)
        out = (r.stdout.strip().split('\n')[-1] if r.stdout.strip() else '') + (' ERR ' + r.stderr[-300:] if r.returncode else '')
        print(os.path.basename(f), cmd[1], '|', out[:150] if cmd[1] == 'add_met_flags.py' else ('ok ' + str(out.count("'lvl'")) + ' units' + (' ERR' + out[-300:] if 'ERR' in out else '')), flush=True)

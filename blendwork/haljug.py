import sys, multiprocessing as mp
sys.path[:0] = ['/home/claude/blendwork', '/mnt/c/Users/cheng/AppData/Local/Temp']
import halidle
halidle.POSES = [('IdleLoop', i / 120) for i in range(0, 120, 4)]
if __name__ == '__main__':
    with mp.Pool(2) as P:
        for r in P.imap(halidle.job, ['314FA', '990FA']): print(*r, flush=True)

"""Channel (凝神) stance, third pick (2026-12-13, owner: "Can you use a fitting animation for channeling? One that reads as focus
and concentration"): the event clip MeditationLoop (seated cross-legged meditation, 400 frames; Jnt_C_Hip at 0.14 against the
idle's 0.94) instead of EmoReadyLoop (chan_ready.py). Same method and output names as chan_ready.py / chan_taichi.py.
  AB_999FA_W0_ChanLoop  <- AE_999F_MeditationLoop
  AB_999MA_W0_ChanLoop  <- AE_999M_MeditationLoop
usage: FW_ANIM=<romfs Animation dir> python3 chan_focus.py <out dir>"""
import sys, os
sys.path.insert(0, '/home/claude/animtool')
import chan_taichi as CT
JOBS = {
    'F': dict(base='AB/999FA/W0/AB_999FA_W0_IdleLoop', src='AE/999F/AE_999F_MeditationLoop', name='AB_999FA_W0_ChanLoop'),
    'M': dict(base='AB/999MA/W0/AB_999MA_W0_IdleLoop', src='AE/999M/AE_999M_MeditationLoop', name='AB_999MA_W0_ChanLoop'),
}
if __name__ == '__main__':
    OUT = sys.argv[1]; os.makedirs(OUT, exist_ok=True)
    for s, J in JOBS.items():
        T, info, I, G, L = CT.tracks(J); js, fac = CT.event_json(I, G, L)
        r = CT.build1(CT.GAME + J['base'] + '.bfres.zst', os.path.join(OUT, J['name'] + '.bfres.zst'), J['base'].split('/')[-1], J['name'], T, js)
        print(J['name'], r, 'frames', L, 'facial', fac, info)

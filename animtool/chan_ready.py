"""Channel (凝神) stance, second pick (2026-12-13, owner: "the close up works for tai chi but change a different animation than
this, it takes too long to complete a full circle"): the event clip EmoReadyLoop (fists clenched, weight forward, a short
breathing loop) instead of TaiChiLoop. Picked in Eden (by me) from four candidates baked one after another into the female
clip (EmoReadyLoop, MainRaiseOverheadLoop, PoseSeriousLoop, EmoPrepareBowLoop) and watched in the R3 close-up on Sophia.
Output, same names as chan_taichi.py (the AnimSet entries of p1rec/channel_stance.py are unchanged):
  AB_999FA_W0_ChanLoop  <- AE_999F_EmoReadyLoop
  AB_999MA_W0_ChanLoop  <- AE_999M_EmoReadyLoop
Same method as chan_taichi.py (its tracks / event_json / build1: the unit's AB idle as the base, SEAM-frame cross-fade to
frame 0, locators kept at the idle, the source's Signal_Facial keys).
usage: FW_ANIM=<romfs Animation dir> python3 chan_ready.py <out dir>"""
import sys, os
sys.path.insert(0, '/home/claude/animtool')
import chan_taichi as CT
JOBS = {
    'F': dict(base='AB/999FA/W0/AB_999FA_W0_IdleLoop', src='AE/999F/AE_999F_EmoReadyLoop', name='AB_999FA_W0_ChanLoop'),
    'M': dict(base='AB/999MA/W0/AB_999MA_W0_IdleLoop', src='AE/999M/AE_999M_EmoReadyLoop', name='AB_999MA_W0_ChanLoop'),
}
if __name__ == '__main__':
    OUT = sys.argv[1]; os.makedirs(OUT, exist_ok=True)
    for s, J in JOBS.items():
        T, info, I, G, L = CT.tracks(J); js, fac = CT.event_json(I, G, L)
        r = CT.build1(CT.GAME + J['base'] + '.bfres.zst', os.path.join(OUT, J['name'] + '.bfres.zst'), J['base'].split('/')[-1], J['name'], T, js)
        print(J['name'], r, 'frames', L, 'facial', fac, info)

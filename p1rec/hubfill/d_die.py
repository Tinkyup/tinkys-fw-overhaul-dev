# Defeat / retreat lines the game ships dummied out (Cleobulus, Myson, Fortuna, Chiara, Churness) or not at all (Orpheus)
D = {'Die': {}}
def X(code, die, ret):
    D['Die']['MID_DIE_%s0' % code] = ('<TH>', '<TH>'); D['Die']['MID_DIE_%s0_01' % code] = die
    D['Die']['MID_RETREAT_%s0' % code] = ('<TH>', '<TH>'); D['Die']['MID_RETREAT_%s0_01' % code] = ret
X('Cle', ("No... Not here... Not in this dung heap...", "不……不该在这里……不该在这粪堆里……"), ("Ugh! My face! I'm leaving. Blame Myson!", "啊！我的脸！我撤了。要怪就怪谬森！"))
X('Mys', ("So this...is how a tool is discarded...", "原来……工具就是这样被丢弃的……"), ("A miscalculation. I will withdraw and revise.", "计算失误。我先撤退，再行修正。"))
X('Fot', ("So even my own thread...runs out...", "原来连我自己的线……也有尽头……"), ("Hmph. Fate bids me withdraw. For now.", "哼。命运要我退下。暂且如此。"))
X('Che', ("Churness... Looks like my luck ran out...", "齐尔涅修……看来我的运气用完了……"), ("Bad draw. I'm pulling back.", "抽到烂牌了。我先撤。"))
X('Cir', ("Snake eyes... Chiara, don't follow me...", "两点……齐厄伊妍，别跟来……"), ("I fold. Somebody cover Chiara!", "我弃牌。谁去掩护齐厄伊妍！"))
X('Orp', ("I waited so long... It was worth it...", "我等了那么久……值得了……"), ("Forgive me. I must rest a while.", "原谅我。我得歇一会儿。"))

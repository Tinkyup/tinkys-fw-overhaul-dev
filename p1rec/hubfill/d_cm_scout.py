# Cleobulus / Myson recruit talk (Scout.msbt), same four parts as every other added recruit:
# m01 pitch, m02 joins, m03 you come back after turning them down, m04 renown too low.
D = {'Scout': {}}
def S(idn, lines):
    for m in ('m01', 'm02', 'm03', 'm04'): D['Scout'][f'MID_LGV_Scout_{idn}_{m}'] = ('<TH>', '<TH>')
    for k, v in lines.items(): D['Scout'][f'MID_LGV_Scout_{idn}_{k}'] = v
S('Cle', {
 'm01_001': ("Cleobulus. Remember it. Thales sent me across\nthe sea, and now I'm stuck in this dung heap.", "我是克雷欧布洛斯，记住了。塔烈斯派我\n渡海而来，结果困在这粪堆里。"),
 'm01_002': ("Your army is the only thing here that isn't\ncompletely hopeless.", "这地方唯一不算彻底没救的，\n就是你的军队。"),
 'm01_003': ("So. Do you want the finest mage in Dagda on\nyour side, or not?", "所以呢？你想不想让鞑古扎最强的\n魔道士站在你这边？"),
 'm02_001': ("Wise choice. Try to keep up, and don't let\nanyone hit my face.", "明智的选择。尽量跟上，\n别让任何人打到我的脸。"),
 'm02_002': ("Myson will tag along, I suppose. He always\ndoes.", "谬森大概也会跟来吧。\n他一向如此。"),
 'm03_001': ("Back already? You made me wait. That's the\nlast time, understood?", "又来了？你让我等了。\n下不为例，听懂了吗？"),
 'm04_001': ("You? Who are you supposed to be?", "你？你算哪根葱？"),
 'm04_002': ("Come back when someone in this dump has\nactually heard of you.", "等这破地方真有人听说过你，\n再来找我。"),
})
S('Mys', {
 'm01_001': ("I am Myson. Cleobulus and I were sent to Dagda\nby Thales. Our way home is... unavailable.", "我是谬森。克雷欧布洛斯和我被塔烈斯\n派来鞑古扎。回去的路……目前不通。"),
 'm01_002': ("I have observed your army for some time. Your\nresults are consistent. I value that.", "我观察你的军队有段时间了。\n你的战果很稳定。我看重这一点。"),
 'm01_003': ("I propose an arrangement. My magic and my\nplanning, in exchange for a place in your ranks.", "我提议一项安排。以我的魔法与谋划，\n换你军中的一席之地。"),
 'm02_001': ("Agreed. I will begin preparing at once.", "同意。我立刻开始准备。"),
 'm02_002': ("If Cleobulus complains, please disregard it. I\nhave found that works best.", "如果克雷欧布洛斯抱怨，请别理会。\n我发现这样最有效。"),
 'm03_001': ("You have returned. I had already revised my\nplans to account for that.", "你回来了。我早已据此\n修订了计划。"),
 'm04_001': ("I have no record of you. I cannot assess\nan unknown.", "我没有关于你的记录。\n无法评估未知之人。"),
 'm04_002': ("Come back when your name appears in the\nreports. I will read them.", "等你的名字出现在报告里再来。\n我会看的。"),
})

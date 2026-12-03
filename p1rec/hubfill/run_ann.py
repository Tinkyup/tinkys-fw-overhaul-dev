import sys; sys.path.insert(0, '/home/claude/p1rec/hubfill')
import engine, d_gods
engine.SPK.update({'Ann': 'アンナ', 'Nin': 'ニネ'})
D = {'GiftReaction': {k: v for k, v in d_gods.D['GiftReaction'].items() if '_Ann_' in k}}
engine.run(D, donors=('Nin',))
b = '_1_M12_Ann_m01'
D = {'LG_1_M12': {'MID_LGA' + b: ('<BLN>Year-end sale!', '<BLN>年终大促！'), 'MID_LGV' + b: ('<TH>', '<TH>'),
     'MID_LGV' + b + '_001': ("The year's almost over, and so is my stock! Everything must go before the Heroic Games wrap up.", "这一年快结束了，我的存货也快清空了！大剑斗祭落幕前，全部都要卖掉。"),
     'MID_LGV' + b + '_002': ("If you've had your eye on something, now's the time, dear.", "要是有看中的东西，现在正是时候，亲爱的。"),
     'MID_LGV' + b + '_003': ("Ohoho. And no, I don't do refunds.", "哦呵呵。还有，概不退款。")}}
engine.run(D, donors=('Gil',))

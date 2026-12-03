import sys,json; sys.path.insert(0,'/home/claude/work72'); from sk import SK
s=SK('/home/claude/work72/Skill.bin')
for k in ('SID_[e]大魔結界（改）[魔防]','SID_[e]大魔結界（極）[魔防]'): s.num(k,81,0)
s.K.ptr.pop(s.o('SID_女神の恩寵（ジュラ）')+s.F[1][3],None); s.log.append(('SID_女神の恩寵（ジュラ）','引数','removed'))
s.val('SID_女神の恩寵',10); s.strs('SID_女神の恩寵',3,['10'])
s.save('/home/claude/work72/Skill.bin'); json.dump(s.log,open('log3.json','w'),ensure_ascii=False); print(s.log)

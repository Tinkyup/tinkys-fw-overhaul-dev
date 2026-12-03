import sys,runpy
sys.path.insert(0,'/home/claude/lord195')
src=open('/home/claude/lord195/bat2.py').read()
NEWN={'Mars':'Twin Jewel Fans','Guzran':'Twin Jewel Fans','Dietrich':'Twin Jewel Fans','Tahonia':'Fists of Black Smoke','Castor':'Elite Hunters','Eshmel':'Aegina Monks','Tialla':'Uplifted Hexers','Noctula':'Lyoshan Bandits','Diego':'Yaaman Alliance','Majide':'Alecto Morningstars','Dante':'Hundun Squad'}
src=src.replace("PLAN=eval(src[src.index(\"PLAN={\")+5:src.index(\"}\\nassert\")+1])","PLAN=eval(src[src.index(\"PLAN={\")+5:src.index(\"}\\nassert\")+1]); PLAN.update(%r)"%NEWN)
assert 'PLAN.update' in src
sys.argv=['bat2.py']+sys.argv[1:]
exec(compile(src,'bat2_new','exec'),{'__name__':'__main__'})

from PIL import Image,ImageDraw
D='/home/claude/blendwork/battle12/skirt-study/r2/'; O='/home/claude/blendwork/battle12/skirt-study/'
for t,lab in [('414MA_W3_IdleLoop_0','rest'),('414MA_W3_IdleDLoop_0','wide-stance'),('414MA_W3_AttackC_40','attack-lunge'),('414MA_W3_AttackC_60','attack-turn')]:
    s=Image.new('RGB',(2*600,700+30),(30,30,30)); d=ImageDraw.Draw(s)
    for i,(l,n) in enumerate([('live','before (installed)'),('free08','after')]):
        s.paste(Image.open(D+f'{l}_{t}_skirt_back.png').convert('RGB').resize((600,700)),(i*600,30)); d.text((i*600+6,8),n+'  '+t,fill=(255,255,255))
    s.save(O+f'credna-skirt-{lab}.jpg',quality=88)
print('ok')

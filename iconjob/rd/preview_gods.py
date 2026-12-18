"""Original 40 px emblems for the three new preview personals."""
import crests as C
from crest_render import *
paths['warpath']=[
'M5 36L3 32L10 25L5 20L7 17L14 21L30 4L38 2L36 11L19 26L23 33L20 35L15 30Z M4 5L12 10L17 4L14 14L4 17L8 12Z M25 23L36 18L31 26L38 29L27 30Z',
'M16 23L35 5L19 24Z','M8 33L14 26L15 29Z']
paths['forgebook']=[
'M2 16Q10 14 19 20V36Q11 30 2 32Z M38 16Q30 14 21 20V36Q29 30 38 32Z M7 3H33Q31 9 25 10L24 13L27 16H13L16 13L15 10Q9 9 7 3Z',
'M6 20L15 23V26L6 23Z M34 20L25 23V26L34 23Z M6 25L15 28V30L6 27Z M34 25L25 28V30L34 27Z','M8 6H32L25 10H15Z']
paths['galeeye']=[
'M1 22Q20 2 39 16Q28 34 10 29Q27 36 35 26Q28 42 7 31L2 27L12 28Q7 26 1 22Z M3 15Q10 1 27 6L33 3L29 10Q14 6 3 15Z',
'M7 21Q20 10 33 17Q20 31 7 21Z']
paths['windstar']=['M20 11L22 17L28 19L22 21L20 27L18 21L12 19L18 17Z']
images={k:render(v) for k,v in [('IconRD_Warpath','r warpath'),('IconRD_ForgeBook','a forgebook'),('IconRD_GaleEye','t galeeye +windstar')]}
d=ROOT/'deliver195/preview12'
sheet(list(images.values()),5,d/'Gods.png',3)
src=ROOT/'onepack/04007EF01F8AE000/Mods/romfs'/C.ARC
C.BACK=d/'before-six'
bak=C.BACK/src.name
if not bak.exists():shutil.copy2(src,bak)
assert bak.read_bytes()==src.read_bytes()
dest=d/'Mods/romfs'/C.ARC
dest.parent.mkdir(exist_ok=True,parents=True)
dest.write_bytes(C.archive(images))
ts=read(dest)[-1];old=read(bak)[-1]
assert len(ts)==len(old)+3 and all(a.name==b.name and a.data==b.data for a,b in zip(ts,old))
for t in ts[-3:]:
 assert np.array_equal(np.array(bc7view.decode_any(t),np.uint8),images[t.name.decode()[:-2]])
print('Verified',len(old),'unchanged and three new crests')

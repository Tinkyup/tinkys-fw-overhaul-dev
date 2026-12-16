"""Offline searchable index and individual PNG exports of the installed designs."""
from crests import *
from html import escape
from base64 import b64encode
import re
s=SK(BACK/'Skill.bin')
specs,links=plan(s)
rows=name_map(s,links)
installed=read(MOD/ARC)[-1]
art={t.name.decode().removesuffix('^q'):t for t in installed}
names=list(specs)+['IconRD_LinBlade','IconRD_LinVigil','IconRD_LinRites']
labels=['All','Commands','Upgrades','Personal','Bonds','Class & other','Lind']
def group(k):
    tag=k[7:]
    if tag.startswith('Lin'):return 'Lind'
    if tag.startswith('Path'):return 'Class & other'
    return {'C':'Commands','T':'Upgrades','P':'Personal','B':'Bonds'}.get(tag[0],'Class & other')
def getnames(key):
    return list(dict.fromkeys(re.sub(r'[\x00-\x1f].*','',str(n)).strip() for n,k in rows[key]))
OUT.mkdir(parents=True,exist_ok=True)
folder=OUT/'PNG'
folder.mkdir(exist_ok=True)
page="""<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Ability icon gallery</title>
<style>
*{box-sizing:border-box}body{margin:0;background:#101920;color:#f9ebd2;font:15px system-ui}main{margin:auto;max-width:1220px;padding:36px 4%}
h1{font:normal clamp(30px,5vw,52px) Georgia;margin:12px 0 22px}small{color:#d8b77b;letter-spacing:.18em;font-size:11px}
header{position:sticky;top:0;background:#101920f5;padding:10px 0 12px;border-bottom:1px solid #736248;z-index:2}
input,button{background:#19262d;color:inherit;border:1px solid #536167;font:inherit;border-radius:4px;padding:8px 12px}
button{cursor:pointer;margin:5px 4px 0 0;font-size:13px}button.on{background:#f0d8aa;color:#162129}input{width:min(75%,420px)}nav{margin:7px 0 0}output{padding-left:12px;color:#d3b683}
section{display:grid;grid-template-columns:repeat(auto-fill,minmax(146px,1fr));gap:1px;background:#2a383d;margin-top:20px}
article{text-align:center;background:#141f27;padding:18px 5px 14px;min-height:145px}article[hidden]{display:none}img{width:80px;image-rendering:pixelated;display:block;margin:auto auto 12px}section.native img{width:40px}p{margin:3px 0;color:#aebcc2;font-size:12px}b{font:normal 17px Georgia}a{color:inherit;text-decoration:none}
</style><main><small>TINKY’S FW OVERHAUL &nbsp; / &nbsp; ART INDEX</small><h1>Ability icons</h1>
<header><input type=search placeholder="Find an ability or skill ID" aria-label="Find an ability" id="query"><output></output><nav>"""
for i,label in enumerate(labels):
    page+=f'<button class="{"on" if not i else ""}" data-kind="{label}">{label}</button>'
page+='<button id="size">Show at 40 px</button></nav></header><section>'
imgs=[]
for key in names:
    img=np.asarray(bc7view.decode_any(art[key]),np.uint8)
    imgs.append(img)
    path=folder/(key+'.png')
    bc7view.png(str(path),img.tolist(),1)
    data=b64encode(path.read_bytes()).decode()
    title=' / '.join(getnames(key))
    ids=' '.join(k for n,k in rows[key])
    page+=f'<article data-cat="{group(key)}" data-id="{escape(ids)}" title="{escape(ids)}"><a href="data:image/png;base64,{data}" download="{key}.png"><img alt="" src="data:image/png;base64,{data}"><b>{escape(title)}</b></a><p>{group(key)}</p></article>'
page+="""</section></main><script>
let cat='All',search=document.querySelector('input'),grid=document.querySelector('section');
function refresh(){let count=0;for(let a of grid.children){a.hidden=(cat!='All'&&cat!=a.dataset.cat)||!(a.textContent+' '+a.dataset.id).toLowerCase().includes(search.value.trim().toLowerCase());if(!a.hidden)count++}document.querySelector('output').value=count+' / '+grid.children.length}
for(let b of document.querySelectorAll('[data-kind]'))b.onclick=()=>{document.querySelector('.on').classList.remove('on');b.classList.add('on');cat=b.dataset.kind;refresh();scrollTo(0,0)}
search.oninput=refresh;document.querySelector('#size').onclick=e=>{e.target.textContent=grid.classList.toggle('native')?'Enlarge icons':'Show at 40 px'};refresh()
</script></html>"""
(OUT/'Gallery.html').write_text(page)
sheet(imgs,2,OUT/'Full set.png')
with ZipFile(OUT.parent/'Ability icons.zip','w',ZIP_DEFLATED) as z:
    for file in [OUT/'Gallery.html',OUT/'Index.csv',*sorted(OUT.glob('*.png')),*[folder/(key+'.png') for key in names]]:
        z.write(file,file.relative_to(OUT))
with ZipFile(OUT.parent/'Ability icons.zip') as z:
    assert z.testzip() is None
    print(len(names),'icons exported',len(z.namelist()),'files')

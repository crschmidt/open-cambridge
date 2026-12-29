"""Prepare one row from the user's own photo copies and property table. Never contacts a City assessor service.
   PY local_start.py ROW [PID]"""
import sys, json, sqlite3, os, hashlib, subprocess, time, tempfile
from email.utils import formatdate
from pathlib import Path
from common import B, W, K; (K/'work').mkdir(exist_ok=True)
sys.path.insert(0,str(K))
import gather, numpy as np
from PIL import Image, ImageOps
row=sys.argv[1]
m=next(o for o in json.load(open(B/'match.json')) if str(o['row'])==row)
import identity
lot=identity.source_rows(W)[1][int(row)][1]
pids=[p for p in m['photos'][:6]]
if not pids: sys.exit(f'No saved photo for {row}')
main=sys.argv[2] if len(sys.argv)>2 else next((p['pid'] for p in pids if p['ml']==lot),pids[0]['pid'])
db=sqlite3.connect(f"file:{B/'db/cambridge.db'}?mode=ro",uri=True)
def blocked(*a,**k): sys.exit('Blocked: this would contact the City assessor service.')
gather.city=blocked
real=gather.fetch
gather.fetch=lambda url,tries=4: real(url,tries) if url.startswith(gather.EPT) else blocked()
gather.records=lambda lot: [dict(pid=main)]
C=['Exterior_Style','Exterior_occupancy','Exterior_NumStories','Exterior_WallType','Exterior_RoofType','Exterior_RoofMaterial','Interior_LivingArea','Condition_YearBuilt']
N=['Style','Occupancy','Number of Stories','Exterior Wall Type','Roof Type','Roof Material','Living Area (sq. ft.)','Year Built']
use=[]
def thumb(f): return np.asarray(ImageOps.exif_transpose(Image.open(f)).convert('L').resize((64,48)),float).ravel()
for p in sorted(pids,key=lambda p:p['pid']!=main):
    a,b=B/f"photos19/{p['pid']}.jpg",B/f"photos21/{p['pid']}.jpg"
    if a.exists(): use.append((a,f"https://housing.crschmidt.net/prop-images/{p['pid']}.jpg"))
    if b.exists() and not(a.exists() and np.corrcoef(thumb(a),thumb(b))[0,1]>.9): use.append((b,f"https://housing.crschmidt.net/cambma-images-2021/{p['pid']}.jpg"))
use=use[:3]
def page(pid,directory=None):
    r=db.execute(f'select {",".join(C)} from Properties where PID=? limit 1',(pid,)).fetchone() or ()
    return dict(pid=pid,exterior=[[n,str(v)] for n,v in zip(N,r) if v not in (None,'','0')],areas=[]),[str(i) for i in range(len(use))],[]
gather.page=page
gather.property_file=lambda u,d: (use[int(u)][0].read_bytes(),formatdate(use[int(u)][0].stat().st_mtime,usegmt=True))
with tempfile.TemporaryDirectory(dir=K/'work') as t:
    sys.argv=['gather',f'row:{row}','--repo',str(W),'--out',t,'--property-id',main]
    gather.main()
    f=Path(t)/row/'facts.json'; x=json.load(open(f))
    for i,p in enumerate(x['photos']): p['url']=use[i][1]
    json.dump(x,open(f,'w'),indent=1)
    if (K/'work'/row).exists(): sys.exit('work folder exists')
    f.parent.rename(K/'work'/row)
for s in ('survey','draft','sheet'):
    r=subprocess.run([sys.executable,str(K/f'{s}.py'),str(K/'work'/row)],capture_output=True,text=True)
    if r.returncode: sys.exit(f'{s}: '+(r.stdout+r.stderr)[-400:])
print('READY',row,[u for _,u in use])

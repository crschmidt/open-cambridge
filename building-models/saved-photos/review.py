"""PY review.py PREFIX ROW...: overlay + painted photo + views for saved rows, 4 to a page."""
import cv2,numpy as np,sys,json,os
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
K=Path(os.environ['OC_WORKTREE'])/'building-models';cv2.setNumThreads(1)
fit=lambda i,w:cv2.resize(i,(w,int(i.shape[0]*w/i.shape[1])),interpolation=cv2.INTER_AREA)
def cell(r):
    d=K/'work'/r;s=json.load(open(K/f'specs/{r}.json'));g=s.get('gate') or {};n=max(1,len(s.get('cameras') or {}))
    I=[]
    c=cv2.imread(str(d/'compare.png'))
    if c is not None: I.append(fit(c[:c.shape[0]//n],1000))
    I.append(fit(cv2.imread(str(d/'views.png')),560))
    H=max(i.shape[0] for i in I);w=np.full((H+22,1560,3),255,np.uint8);x=0
    for i in I: w[22:22+i.shape[0],x:x+i.shape[1]]=i;x+=i.shape[1]
    m=s['check']['model'];t=s['check'].get('walk_today') or {}
    cv2.putText(w,f"{r} {s['address']} roof {m['median_ft']} in1 {m['within_1ft']:.0%} | City {t.get('median_ft')} | gate {'pass' if g.get('pass') else g.get('why')} | cams {len(s.get('cameras') or {})}"[:190],(4,16),0,.48,(0,0,200),1,cv2.LINE_AA);return w
R=sys.argv[2:]
with ThreadPoolExecutor(4) as e: C=list(e.map(cell,R))
for i in range(0,len(C),4): cv2.imwrite(f'{sys.argv[1]}{i//4}.jpg',np.vstack(C[i:i+4]),[1,85]);print(i//4,R[i:i+4])

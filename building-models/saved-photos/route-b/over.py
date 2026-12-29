import numpy as np,cv2,pickle
from PIL import Image,ImageDraw
p=np.load('OUT/cam252.npy');R=cv2.Rodrigues(p[:3])[0]
i=Image.open('OUT/garage.jpg').convert('RGB');o=i.copy();d=ImageDraw.Draw(o)
def pr(V):
    c=(V-p[3:6])@R.T;a=c[:,:2]/c[:,2:];a=a*(1+p[7]*(a**2).sum(1))[:,None]*p[6]*1000+[2000,1500];return (a-[2900,1550])*1.5
B=pickle.load(open('building-models/work/252/parts.pkl','rb'))
for n,m,_,V,F in B['parts']:
    if m=='ground': continue
    V=np.asarray(V,float);F=np.asarray(F);t=V[F];N=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]);L=np.linalg.norm(N,axis=1);ok=L>1e-6;F=F[ok];t=t[ok];N=N[ok]/L[ok][:,None]
    front=((p[3:6]-t[:,0])*N).sum(1)>0; E={}
    for k,(a,b,c) in enumerate(F):
        for e in((a,b),(b,c),(c,a)): E.setdefault(tuple(sorted((tuple(V[e[0]].round(3)),tuple(V[e[1]].round(3))))),[]).append(k)
    for e,ks in E.items():
        if not any(front[k] for k in ks): continue
        if len(ks)>1 and all(abs(N[ks[0]]@N[k])>.98 for k in ks): continue
        q=pr(np.array(e)); d.line([tuple(q[0]),tuple(q[1])],fill='red',width=3)
w=Image.new('RGB',(1650,1425+1500),'white');w.paste(o,(0,0));v=Image.open('building-models/work/252/views.png').convert('RGB');v.thumbnail((1650,1500));w.paste(v,(0,1425));w.save('OUT/over.jpg',quality=85);print(v.size)

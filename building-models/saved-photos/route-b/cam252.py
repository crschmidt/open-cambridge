import json,numpy as np,cv2,sys
from scipy.optimize import least_squares
q=np.load('building-models/work/252/points.npy');X,Y,Z=q.T[:3]
m=(X>-79)&(X<-40)&(Y>-2)&(Y<6)&(abs(.73*Y+23.416-.003*X-Z)<.5)
print('roof right part: x',np.percentile(X[m],[0,1,99,100]).round(2),'y min',np.sort(Y[m])[:6].round(2))
m2=(X>-79)&(X<-40)&(Y>22)&(Y<31)&(abs(-.735*Y+43.65-.009*X-Z)<.5); print('left eave y',np.sort(Y[m2])[-6:].round(2),'ridge y',(43.65-23.416)/(1.465))
g=(abs(X)<17)&(abs(.711*X+22.3-Z)<.4)&(X<-9); print('garage eave x',np.sort(X[g])[:8].round(2),'z',Z[g][np.argsort(X[g])[:5]].round(2),'y',Y[g].min().round(2),Y[g].max().round(2))
W,H=4000,3000
ex0,ex1,ey=-76.3,-42.5,1.05
rz=lambda x,y:.73*y+23.416-.003*x
P=[(2317,697,ex0,ey,rz(ex0,ey)),(3090,1338,ex1,ey,rz(ex1,ey)),(1705,460,ex0,13.8,rz(ex0,13.8)),
   (3753,2403,-13.4,None,0.35)]
P=[p for p in P if p[3] is not None]
V=[(2306,900,2316,2480,-76.3,1.05,1,1),(2992,1400,3030,1780,-42.5,1.05,-1,1),(3040,1900,3085,2290,-53.9,-.9,.2,.4),(3115,1900,3160,2390,-48.1,-.9,-.2,.4)]
R=[(3040,1749),(3473,1703),(3953,1653)]; Eav=[(3127,1971),(3567,1947),(3993,1913)]; G=[(3613,2387),(3753,2404)]
can=[(3331,2083,4.0),(3659,2077,-4.2)]
def proj(p,X):
    R_=cv2.Rodrigues(p[:3])[0]; c=(np.atleast_2d(X)-p[3:6])@R_.T; f=p[6]*1000; a=c[:,:2]/c[:,2:]; r2=(a**2).sum(1)
    a=a*(1+p[7]*r2)[:,None]; return np.c_[W/2+f*a[:,0],H/2+f*a[:,1]],c[:,2]
def line(p,a,b,uv):
    s,_=proj(p,[a,b]);d=s[1]-s[0];n=np.array([d[1],-d[0]])/np.hypot(*d); return (np.array(uv)-s[0])@n
def seg(p,x,z,uv): # local tangent of a curved line
    ys=np.linspace(-22,22,45); s,_=proj(p,[(x,y,z) for y in ys]); out=[]
    for u,v in uv:
        i=np.clip(np.argsort(abs(s[:,0]-u))[:2],0,44); a,b=s[i]; t=(u-a[0])/(b[0]-a[0]+1e-9); out.append(v-(a[1]+t*(b[1]-a[1])))
    return np.array(out)
def res(p,full=False):
    s,z=proj(p,[a[2:] for a in P]); o={'marks':(s-np.array([a[:2] for a in P])).ravel()}
    r=[]
    for u1,v1,u2,v2,x,y,a,b in V:
        x+=a*p[9];y+=b*p[9]
        r+=list(line(p,(x,y,3),(x,y,18),[(u1,v1),(u2,v2)]))
    o['vert']=np.array(r); o['ridge']=seg(p,-.2,22.3,R); o['eave']=seg(p,-14.4,12.2,Eav); o['ground']=seg(p,-13.4,.35,G)
    # canopy ends: vertical planes y=4,-4.2 at x=-15, height p[8]
    s,_=proj(p,[(-15,y,p[8]) for *_,y in can]); o['canopy']=(s-np.array([a[:2] for a in can])).ravel()
    if full: return o
    w=np.concatenate([o['marks'],o['vert'],o['ridge'],o['eave'],o['ground'],o['canopy']])/8
    return np.r_[w,(p[5]-4.8)/2,p[7]/.1,(p[6]-2.9)/.8,(p[9]-1.2)/.4,50*np.minimum(z-3,0)]
best=None
for cx in(-120,-105,-95):
  for cy in(-20,-8,5):
    C=np.array([cx,cy,5]);T=np.array([-60,5,14.]);z=T-C;z/=np.linalg.norm(z);x=np.cross(z,[0,0,1]);x/=np.linalg.norm(x);M=np.array([x,np.cross(z,x),z])
    s=least_squares(res,np.r_[cv2.Rodrigues(M)[0][:,0],C,2.9,0,8.8,1.2],loss='soft_l1',x_scale='jac',max_nfev=600)
    if best is None or s.cost<best.cost: best=s
p=best.x; print('cost',best.cost,'C',p[3:6].round(1),'f',p[6].round(3),'k',p[7].round(3),'canopy z',p[8].round(2),'overhang',p[9].round(2))
for k,v in res(p,True).items(): print(k,v.round(0))
np.save(S:='OUT/cam252.npy',p)

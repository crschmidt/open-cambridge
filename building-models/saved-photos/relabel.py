"""Relabel roof returns the survey calls vegetation, only inside the footprint and only where they lie on a smooth patch."""
import json,sys,numpy as np,shapely
from pathlib import Path
from common import K
from shapely.geometry import Polygon
from scipy.spatial import cKDTree
for r in sys.argv[1:]:
    d=K/'work'/r; o=d/'points-original.npy'
    if not o.exists(): (d/'points.npy').rename(o)
    q=np.load(o); f=json.load(open(d/'facts.json')); g=Polygon(max(f['footprint'],key=len))
    i=np.flatnonzero(shapely.contains_xy(g.buffer(.3),q[:,0],q[:,1])&(q[:,2]>6)&(q[:,4]==1)); P=q[i,:3]; k=cKDTree(P).query(P,9)[1]
    e=np.array([np.sqrt(np.linalg.eigvalsh(np.cov((P[a]-P[a].mean(0)).T))[0]) for a in k]); ok=i[(e<.25)&(q[i,3]!=6)]
    n=q.copy(); n[ok,3]=6; np.save(d/'points.npy',n); print(r,'inside',len(i),'relabeled',len(ok),'from classes',np.unique(q[ok,3]))

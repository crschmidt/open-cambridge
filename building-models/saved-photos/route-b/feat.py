import numpy as np,cv2
from scipy.optimize import brentq
p=np.load('OUT/cam252.npy');R=cv2.Rodrigues(p[:3])[0];C=p[3:6];f=p[6]*1000
def ray(g):
    u,v=2900+g[0]/1.5-2000,1550+g[1]/1.5-1500; a=np.array([u,v])/f; r=np.hypot(*a)
    t=brentq(lambda t:t*(1+p[7]*t*t)-r,0,3); a=a*t/r; return np.r_[a,1]@R
def wall(g,x=-12.6): d=ray(g);s=(x-C[0])/d[0];return (C+s*d).round(2)[1:]
def roof(g,a=.711,c=22.32): d=ray(g);s=(a*C[0]+c-C[2])/(d[2]-a*d[0]);return (C+s*d).round(2)
F=dict(left_garage_trim=[(650,850),(684,1108)],left_open=[(635,878),(672,1075)],door_trim=[(808,853),(1015,850),(850,1240),(1065,1245)],door_leaf=[(838,873),(990,870),(880,1222),(1035,1228)],right_garage_trim=[(1188,840),(1250,1280)],right_open=[(1222,870),(1282,1278),(1640,870)],pane=[(1262,893),(1362,945)],lamps=[(764,920),(1071,917)])
for k,v in F.items(): print(k,[tuple(wall(g)) for g in v])
print('canopy',[tuple(wall(g,-15)) for g in [(645,800),(1138,790),(652,835),(1138,826)]])
for k,v in dict(s1=[(460,437),(437,533)],s2=[(582,425),(706,422),(562,525),(690,520)],s3=[(1097,380),(1243,375),(1085,485),(1240,478)],s4=[(1396,352),(1552,345),(1397,455),(1558,447)]).items(): print(k,[tuple(roof(g)) for g in v])
print('eave',[tuple(wall(g,-14)) for g in [(340,632),(1000,595),(1640,545)]],'ridge',[tuple(wall(g,-.2)) for g in [(210,298),(860,230),(1580,155)]])
print('visible y range at right photo edge',wall((1650,1100)))

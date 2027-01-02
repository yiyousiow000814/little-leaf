# low coasts as the 3D world shapes them (Coast-Sync, 2026-12-27): values as in the 16-bit height map, metres = value / 50 - 200.
# A cell takes the new value only where the map still has the old one; a cell that has it already is left; any other cell is kept and listed.
import os,csv,numpy as np
_D=os.path.dirname(os.path.abspath(__file__))
def _one(H,name,out):
    p=os.path.join(_D,name)
    if not os.path.exists(p): return H,0,0
    a=np.loadtxt(p,delimiter=',',skiprows=1,dtype=int,ndmin=2);c,r,b,n=a[:,0],a[:,1],a[:,2],a[:,3];q=np.clip(np.round((H+200)*50),0,65535).astype(int)[r,c]
    # (up to 0.7 m off is only the ground levelled for a house moved nearby: the shape of the 3D coast wins)
    ok=(np.abs(q-b)<=35)&(q!=n);bad=~ok&(q!=n);H=H.copy();H[r[ok],c[ok]]=n[ok]/50-200;out+=[(name,int(x)*6+3,int(y)*6+3,int(u)/50-200,int(v)/50-200,int(w)/50-200) for x,y,u,v,w in zip(c[bad],r[bad],b[bad],n[bad],q[bad])]
    return H,int(ok.sum()),int(bad.sum())
def lay(G,WL):
    out=[];G,a,b=_one(np.asarray(G,float),'coast3d_heights.csv',out);w=np.where(np.isfinite(WL)&(WL>-900),WL,-200.);w,c,d=_one(w,'coast3d_water.csv',out)
    with open(os.path.join(_D,'coast3d_conflicts.csv'),'w') as f: f.write('file,east_m,south_m,before_m,after_m,map_m\n');[f.write(f'{o[0]},{o[1]},{o[2]},{o[3]:.2f},{o[4]:.2f},{o[5]:.2f}\n') for o in out]
    print('coast of the 3D world: heights laid',a,'kept',b,'water laid',c,'kept',d);return G,np.where(w<=-199.99,np.nan,w)

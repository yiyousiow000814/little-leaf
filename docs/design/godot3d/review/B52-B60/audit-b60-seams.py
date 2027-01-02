from pathlib import Path
import json,struct,zlib,numpy as np
P=Path(__file__).resolve().parent
def query(v,x,z):
 A=v[:,0,[0,2]];e=v[:,1,[0,2]]-A;f=v[:,2,[0,2]]-A;d=np.array([x,z])-A;den=e[:,0]*f[:,1]-e[:,1]*f[:,0]
 u=np.divide(d[:,0]*f[:,1]-d[:,1]*f[:,0],den,out=np.full_like(den,1e8),where=abs(den)>1e-10);w=np.divide(e[:,0]*d[:,1]-e[:,1]*d[:,0],den,out=np.full_like(den,1e8),where=abs(den)>1e-10)
 return [(int(j),float(v[j,0,1]+u[j]*(v[j,1,1]-v[j,0,1])+w[j]*(v[j,2,1]-v[j,0,1]))) for j in np.where((u>=-1e-8)&(w>=-1e-8)&(u+w<=1.00000001))[0]]
old={}
for p in (P/'old-seam-packets').glob('*.bin'):
 b=p.read_bytes();n,l=struct.unpack_from('<II',b);v=zlib.decompress(b[8:8+l]);assert len(v)==n
 old[int(p.stem)]=np.frombuffer(v,'<f4').reshape(-1,3,3).astype(float)
out=[]
for end,k,a,b,d in [('east','a',[9272.619,7119.325],[9273.416,7103.285],1),('west','k',[8220.211,7104.484],[8225.354,7128.982],-1)]:
 v=np.fromfile(P/f'collision-static/{k}-faces.bin','<f4').reshape(-1,3,3).astype(float)+[9100,66,7099]
 a=np.array(a);b=np.array(b);u=b-a;u/=np.linalg.norm(u);normal=np.array([-u[1],u[0]])
 if np.sign(normal[0])!=d:normal=-normal
 for f in np.linspace(.05,.95,19):
  q=a+(b-a)*f;inside=q-normal*.05;outside=q+normal*.05
  nv=sorted(query(v,*inside),key=lambda h:-h[1])
  ov=sorted([(off,i,h) for off,vs in old.items() for i,h in query(vs,*outside)],key=lambda h:-h[2])
  assert nv and ov
  diff=nv[0][1]-ov[0][2];r=dict(end=end,f=float(f),seam=q.tolist(),old_point=outside.tolist(),new_point=inside.tolist(),old_top=ov[0],new_top=nv[0],delta=diff)
  out.append(r)
 for row in out[-19:]:print(row['end'],round(row['f'],2),row['seam'],row['old_top'],row['new_top'],'delta',round(row['delta'],5))
(P/'B60-seam-check.json').write_text(json.dumps(out,indent=2)+'\n')
east=[r['delta'] for r in out if r['end']=='east'];west=[r['delta'] for r in out if r['end']=='west']
print('east min/max',min(east),max(east),'west min/max',min(west),max(west),'west > current .295m step',sum(q>.295 for q in west))

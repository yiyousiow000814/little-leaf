from pathlib import Path
import json,struct,zlib,math,numpy as np
P=Path(__file__).resolve().parent
O=np.array([6149.55,20.4,10849.54]);c=math.cos(math.radians(6.92));s=math.sin(math.radians(6.92));M=np.stack([[c,0,-s],[0,1,0],[s,0,c]],axis=1)
rgb=np.array([185,188,192])/255.;color=np.where(rgb<.04045,rgb/12.92,((rgb+.055)/1.055)**2.4)
parts=[]
for key,row in json.loads((P/'rail-lines.json').read_text()).items():
 raw=zlib.decompress((P/f'rail-page{key}.zlib').read_bytes());assert len(raw)==row[-1]
 n=struct.unpack('<6I',raw[:24]);assert 24+sum(n)==len(raw)
 v=np.frombuffer(raw[24:24+n[0]],'<f4').reshape(-1,3).astype(float)+np.array(row[:3]);pos=24+n[0]+n[1];co=np.frombuffer(raw[pos:pos+n[2]],'<f4').reshape(-1,4);pos+=n[2];idx=np.frombuffer(raw[pos:pos+n[3]],'<i4').reshape(-1,3)
 top=np.all(np.all(np.isclose(co[idx][:,:,:3],color,atol=2e-6),axis=2),axis=1);parts.append((v[idx[top]]-O)@M)
old=np.concatenate(parts);parts=[]
for fp in sorted((P/'rail-static').glob('track_*_*.bin')):
 b=fp.read_bytes();n,k=struct.unpack_from('<II',b);v=np.frombuffer(b,'<f4',n*3,8).reshape(-1,3);idx=np.frombuffer(b,'<i4',k,8+n*12);tri=v[idx].reshape(-1,3,3);top=np.all(np.isclose(tri[:,:,1],-1.1,atol=1e-5),axis=1);parts.append(tri[top].astype(float))
new=np.concatenate(parts)
def heads(t,z,eps=1e-8):
 p=[]
 for tri in t[(t[:,:,2].min(1)<=z+eps)&(t[:,:,2].max(1)>=z-eps)]:
  for j,k in [(0,1),(1,2),(2,0)]:
   a,b=tri[j],tri[k]
   if min(a[2],b[2])-eps<=z<=max(a[2],b[2])+eps and abs(b[2]-a[2])>1e-9:
    q=a+(b-a)*(z-a[2])/(b[2]-a[2]);p.append((float(q[0]),float(q[1]+O[1])))
 p=sorted(p);g=[]
 for x,y in p:
  if not g or x-g[-1][-1][0]>.13:g.append([])
  g[-1].append((x,y))
 return [((a[0][0]+a[-1][0])/2,float(np.mean([v[1] for v in a]))) for a in g]
north=float(new[:,:,2].min()); rows=[]
for z in [north,-54.5]:
 a=heads(old,z);b=heads(new,max(z,north+0.0001));assert len(a)==len(b)==6
 for i,((ox,oy),(nx,ny)) in enumerate(zip(a,b)):
  world=O+np.array([ox,oy-O[1],z])@M.T;target=O+np.array([nx,ny-O[1],z])@M.T
  rows.append(dict(local_z=z,rail=i+1,old_x=ox,old_y=oy,new_x=nx,new_y=ny,delta_y=oy-ny,delta_local_x=ox-nx,old_world=world.tolist(),new_world=target.tolist()))
print('authored steel northmost local Z',north)
for row in rows:print('Z %.4f rail %d old %.4f new %.4f dy %.4f dx %.4f'%(row['local_z'],row['rail'],row['old_y'],row['new_y'],row['delta_y'],row['delta_local_x']))
roads=next(r for r in json.loads((P/'roads.json').read_text())['道路'] if r['名字']=='站前路');r=np.array(roads['线形'],float);vv=r[1:,:2]-r[:-1,:2]
b={}
for fp in P.glob('old-street-*.bin'):
 off=int(fp.stem.removeprefix('old-street-'));data=fp.read_bytes();sz,m=struct.unpack_from('<II',data);raw=zlib.decompress(data[8:8+m]);assert len(raw)==sz;b[off]=np.frombuffer(raw,'<f4').reshape(-1,3,3).astype(float)
roadrows=[]
for x,y,z in json.loads((P/'plaza.json').read_text())['圆环出口接站前路的中线']:
 q=np.array([x,z]);u=np.clip(np.einsum('ij,ij->i',q-r[:-1,:2],vv)/np.einsum('ij,ij->i',vv,vv),0,1);near=r[:-1,:2]+u[:,None]*vv;ds=np.linalg.norm(near-q,axis=1);i=int(ds.argmin());h=r[i,2]+u[i]*(r[i+1,2]-r[i,2]);hits=[]
 for off,t in b.items():
  a=t[:,0,[0,2]];v=t[:,1,[0,2]]-a;w=t[:,2,[0,2]]-a;d=q-a;den=v[:,0]*w[:,1]-v[:,1]*w[:,0];ok=np.abs(den)>1e-10
  l=np.divide(d[:,0]*w[:,1]-d[:,1]*w[:,0],den,out=np.full_like(den,1e8),where=ok);rr=np.divide(v[:,0]*d[:,1]-v[:,1]*d[:,0],den,out=np.full_like(den,1e8),where=ok)
  for j in np.where((l>=-1e-8)&(rr>=-1e-8)&(l+rr<=1.00000001))[0]:
   oldh=float(t[j,0,1]+l[j]*(t[j,1,1]-t[j,0,1])+rr[j]*(t[j,2,1]-t[j,0,1]));hits.append([off,int(j),oldh])
 roadrows.append(dict(plaza_point=[x,y,z],road_profile_y=float(h),horizontal_distance=float(ds[i]),plaza_minus_profile=float(y-h),runtime_raw_hits=hits))
 print('plaza',x,y,z,'profile',float(h),'old raw',hits)
(P/'B59-actual-seams.json').write_text(json.dumps({'new_rail_north_z':north,'rail':rows,'road':roadrows},indent=2)+'\n')

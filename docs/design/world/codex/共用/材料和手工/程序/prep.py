"""给每一片三角形写上「这是哪一块料、哪个方向、离边多远」。样板只算镜头四周。
输出 finish.bin（每条：3 个顶点一组，每个顶点 10 个数）和 finish.json：路径 -> 偏移 -> [种类名, 起点, 顶点数]"""
import json,struct,zlib,sys,os
from pathlib import Path
from collections import defaultdict
import numpy as np
ROOT=Path('/home/user/cx/game');T={'coast':(6661,11306),'snow':(11366,3060),'resin':(0,0),'ridge':(0,0),'oldcity':(10068,10155)}
if len(sys.argv)>1:T={a.split(',')[0]:tuple(map(float,a.split(',')[1:3])) for a in sys.argv[1:]}
R=48
def rd(fp,take=True):
    s,l=struct.unpack('<II',fp.read(8))
    if not take:fp.seek(l,1);return s
    return np.frombuffer(zlib.decompress(fp.read(l)),'<f4')
KEEP={'Foothills','Herringbone','WetSetts','Walls','Timber','Stone','Roofs','SnowDrift','Kerb','Sidewalk','Paving','Joinery','SandRoad','Asphalt','Path','Paint','OldPavers','Stucco','Props','Windows'}
GROUND={'Kerb','Sidewalk','Paving','Asphalt','SandRoad','Path','OldPavers','WetSetts','Herringbone'};ANG=0.
def attrs(name,v,n,col=None):
    """v (m,3,3)"""
    m=len(v);k=np.round(v*500).astype(np.int64)
    key=(k[...,0]*73856093)^(k[...,1]*19349663)^(k[...,2]*83492791)
    if col is not None and name in('Timber','Joinery','Props','Paint'):key=key+(np.round(col.reshape(-1,3,4)[...,:3]*500).astype(np.int64)@np.array([19,3571,900001]))*131
    _,ids=np.unique(key.reshape(-1),return_inverse=True);ids=ids.reshape(m,3)
    fn=np.cross(v[:,1]-v[:,0],v[:,2]-v[:,0]);ar=np.linalg.norm(fn,axis=1);fn/=np.maximum(ar,1e-9)[:,None]
    # 连在一起的三角形是一块料
    from scipy.sparse import coo_matrix;from scipy.sparse.csgraph import connected_components
    N=ids.max()+1;g=coo_matrix((np.ones(2*m),(np.r_[ids[:,0],ids[:,1]],np.r_[ids[:,1],ids[:,2]])),(N,N));_,lab=connected_components(g,False);comp=lab[ids[:,0]].copy()
    if name in('Timber','Joinery'):                            # 一整面钉在一起的板：一片一片拆开
        L=np.stack([np.linalg.norm(v[:,(i+1)%3]-v[:,(i+2)%3],axis=1) for i in range(3)],1);g=L.argmax(1);r=np.arange(m)
        a,b=ids[r,(g+1)%3],ids[r,(g+2)%3];kk=np.minimum(a,b)*N+np.maximum(a,b);_,pair=np.unique(np.stack([kk,np.round(fn@[3.,5.,7.],1)*10],1),axis=0,return_inverse=True);pair=pair.ravel()
        for q in np.nonzero(np.bincount(comp)>14)[0]:
            t=np.nonzero(comp==q)[0];p=v[t].reshape(-1,3);p=p-p.mean(0);w,V=np.linalg.eigh(p.T@p)
            sl=np.sort(L[t],1);long=np.median(sl[:,1]/np.maximum(sl[:,0],1e-4))>6
            if np.ptp(p@V[:,1])>.45:
                if long:comp[t]=N+pair[t]
                else:comp[t]=2*N+m+np.round(v[t].mean(1)[:,1]/.25).astype(int)%997   # 叠原木：同一根是一块
    # 边：另一边的三角形朝别的方向就是棱
    e={}
    dist=np.full((m,3),9.);A=np.sort(np.stack([ids[:,[1,2]],ids[:,[2,0]],ids[:,[0,1]]],1),2);code=A[...,0]*N+A[...,1]
    o=np.argsort(code.reshape(-1),kind='stable');c=code.reshape(-1)[o];st=np.r_[0,np.nonzero(np.diff(c))[0]+1,len(c)]
    hard=np.zeros(3*m,bool)
    if name!='SnowDrift':
        cen=v.mean(1);sg=np.sign((fn*n.mean(1)).sum(1));sg[sg==0]=1;run=np.diff(st);mx=min(int(run.max()),6)
        for g1 in range(mx):
            for g2 in range(g1+1,mx):
                s0=st[:-1][run>g2];t1=o[s0+g1];t2=o[s0+g2];i,j=t1//3,t2//3
                bent=np.abs((fn[i]*fn[j]).sum(1))<.82;out_=((fn[i]*sg[i][:,None])*(cen[j]-cen[i])).sum(1)<.0005
                h=bent&out_&(i!=j);hard[t1[h]]=True;hard[t2[h]]=True
    hard=hard.reshape(m,3)
    for i in range(3):
        p,a,b=v[:,i],v[:,(i+1)%3],v[:,(i+2)%3];h=ar/np.maximum(np.linalg.norm(b-a,axis=1),1e-6);dist[:,i]=np.where(hard[:,i],h,-1.)
    global WALL;WALL=np.zeros(m,bool)
    out=np.zeros((m,3,10),np.float32)
    # 每个角到三条棱的距离：对着的那条是高，另外两条是 0；不是棱就写 9
    for corner in range(3):
        for ed in range(3):out[:,corner,4+ed]=np.where(dist[:,ed]<0,9.,dist[:,ed] if corner==ed else 0.)
    nn=n.mean(1);nn/=np.maximum(np.linalg.norm(nn,axis=1),1e-9)[:,None]
    order=np.argsort(comp,kind='stable');cs=comp[order];st=np.r_[0,np.nonzero(np.diff(cs))[0]+1,m]
    for a,b in zip(st[:-1],st[1:]):
        t=order[a:b];p=v[t].reshape(-1,3);u=np.unique(np.round(p,3),axis=0);c=u.mean(0);d=u-c
        if name=='Timber' and len(t)>=8 and np.abs(nn[t]@nn[t[0]]).min()>.99 and abs(nn[t[0],1])<.3 and np.ptp(d@np.cross([0,1,0],nn[t[0]]))>1. and np.ptp(d[:,1])>.7:WALL[t]=True
        # 长的那个方向：最长的棱
        ed=(v[t][:,[1,2,0]]-v[t]).reshape(-1,3);L=np.linalg.norm(ed,axis=1)
        ax=np.zeros(3);
        w,V=np.linalg.eigh(d.T@d+np.eye(3)*1e-9);ax=V[:,2]
        flat=w[1]>w[2]*.12
        f=nn[t]
        horiz=np.cross([0,1,0],f);hl=np.linalg.norm(horiz,axis=1);horiz=np.where(hl[:,None]>.25,horiz/np.maximum(hl,1e-6)[:,None],[1,0,0])
        if name in('Walls','Stone','Roofs','SnowDrift','Kerb','Sidewalk','Paving','Asphalt','SandRoad','Path') or flat and name not in('Timber','Joinery'):U=horiz
        else:
            U=np.tile(ax,(len(t),1));U-= (U*f).sum(1)[:,None]*f;l=np.linalg.norm(U,axis=1);U=np.where(l[:,None]>.3,U/np.maximum(l,1e-6)[:,None],horiz)
        if name in GROUND:                                     # 地面顺着这条街铺，不管每片朝哪
            up=np.abs(f[:,1])>.55;U=np.where(up[:,None],[np.cos(ANG),0,np.sin(ANG)],U)
            W=np.where(up[:,None],[-np.sin(ANG),0,np.cos(ANG)],np.cross(f,U))
        else:W=np.cross(f,U)
        seed=(np.sin(c@[12.9898,78.233,37.719])*43758.5453)%1
        base=np.zeros(3) if name in('Walls','Stone','SnowDrift','Kerb','Sidewalk','Paving','Asphalt','SandRoad','Path','Roofs') else c
        q=v[t]-base;out[t,:,0]=(q*U[:,None]).sum(2);out[t,:,1]=(q*W[:,None]).sum(2)
        out[t,:,2]=seed;out[t,:,3]=min(1,np.ptp((d@V)[:,1]))
        out[t,:,7:10]=U[:,None]
    return out
def snow(v,c,who,mid,layer):
    """雪堆重新做：细分、抹匀、顺着风起几道浅纹，边上不动"""
    v=v.astype(np.float64);c=c.reshape(-1,3,4).mean(1)
    for it in range(5):
        # 只分近处的长边；按边来分，两边一起分，不会裂
        E=np.stack([v,v[:,[1,2,0]]],2);mm=E.mean(2);L=np.linalg.norm(E[:,:,0]-E[:,:,1],axis=2);D=np.hypot(mm[...,0]-mid[0],mm[...,2]-mid[1]);cut=L>.24+np.maximum(D-18,0)*.09
        if not cut.any():break
        nv=[];nc=[];nw=[];num=cut.sum(1)
        def put(t,*q):
            for a in q:nv.append(np.stack(a,1));nc.append(c[t]);nw.append(who[t])
        t=np.nonzero(num==0)[0];put(t,(v[t,0],v[t,1],v[t,2]))
        t=np.nonzero(num==3)[0];p,m=v[t],mm[t];put(t,(p[:,0],m[:,0],m[:,2]),(m[:,0],p[:,1],m[:,1]),(m[:,2],m[:,1],p[:,2]),(m[:,0],m[:,1],m[:,2]))
        for r in range(3):
            i,j,k=r,(r+1)%3,(r+2)%3
            t=np.nonzero((num==1)&cut[:,i])[0];p,m=v[t],mm[t];put(t,(p[:,i],m[:,i],p[:,k]),(m[:,i],p[:,j],p[:,k]))
            t=np.nonzero((num==2)&~cut[:,i])[0];p,m=v[t],mm[t];put(t,(p[:,i],p[:,j],m[:,j]),(p[:,i],m[:,j],m[:,k]),(m[:,k],m[:,j],p[:,k]))
        v=np.concatenate(nv);c=np.concatenate(nc);who=np.concatenate(nw)
    k=np.c_[np.round(v.reshape(-1,3)*400).astype(np.int64),np.repeat(layer[who],3)];_,first,ids=np.unique(k,axis=0,return_index=True,return_inverse=True);ids=ids.reshape(-1,3);P=v.reshape(-1,3)[first].copy();N=len(P);lay_=k[first,3]
    from scipy.spatial import cKDTree
    f=np.cross(v[:,1]-v[:,0],v[:,2]-v[:,0]);ar=np.zeros(N)
    for i in range(3):np.add.at(ar,ids[:,i],np.linalg.norm(f,axis=1))
    # 朝上的面才算雪面；同一个地方上下两层时跟自己那层走
    near=np.hypot(P[:,0]-mid[0],P[:,2]-mid[1])<26;q=np.nonzero(near)[0];R0=1.05;t=cKDTree(P[:,[0,2]]);n=np.zeros((N,3));n[:,1]=1
    for i in range(3):
        g=f*np.where(f[:,1:2]<0,-1,1);np.add.at(n,ids[:,i],g)
    n/=np.linalg.norm(n,axis=1)[:,None]
    M=t.sparse_distance_matrix(cKDTree(P[q][:,[0,2]]),R0,output_type='coo_matrix');i,j,d=M.row,q[M.col],M.data
    w=ar[i]*(1-(d/R0)**2)**2*np.exp(-((P[i,1]-P[j,1])/.5)**2)*(lay_[i]==lay_[j])+1e-12;dx,dz,y=P[i,0]-P[j,0],P[i,2]-P[j,2],P[i,1]-P[j,1]
    B=lambda a:np.bincount(j,w*a,N);W=np.maximum(B(np.ones(len(w))),1e-9);mx,mz,my=B(dx)/W,B(dz)/W,B(y)/W;off=np.hypot(mx,mz)/R0
    xx,zz,xz,xy,zy=B(dx*dx)/W-mx*mx+1e-4,B(dz*dz)/W-mz*mz+1e-4,B(dx*dz)/W-mx*mz,B(dx*y)/W-mx*my,B(dz*y)/W-mz*my;D=xx*zz-xz*xz;gx=(xy*zz-zy*xz)/D;gz=(zy*xx-xy*xz)/D
    ok=near&(D>1e-6);k=np.clip((.42-off)/.25,0,1);k=k*k*(3-2*k)*ok
    P0=P.copy();P[:,1]+=np.clip(my-gx*mx-gz*mz,-.22,.14)*k
    x,z=P[:,0],P[:,2];wv=np.sin(x*1.1+z*.5+1.7*np.sin(z*.43))*.5+np.sin(x*2.3-z*1.4+2*np.sin(x*.37))*.3;P[:,1]+=wv*.03*k
    nn=np.stack([-gx,np.ones(N),-gz],1);nn/=np.linalg.norm(nn,axis=1)[:,None];n=np.where(ok[:,None],nn,n)
    # 雪边：化一点、踩一点，不会是直线
    u=(1-k)*ok*.07;P[:,0]+=u*(np.sin(z*5.1+1.3*np.sin(x*2.2))+.6*np.sin(z*11.3+x*4.));P[:,2]+=u*(np.sin(x*4.7+1.1*np.sin(z*2.6))+.6*np.sin(x*12.1-z*3.7))
    pc=np.zeros((N,4));cnt=np.zeros(N)
    for i in range(3):np.add.at(pc,ids[:,i],c);np.add.at(cnt,ids[:,i],1)
    pc/=cnt[:,None];pc[:,:3]=pc[:,:3]*.12+np.array([.93,.955,.985])*.88
    print('雪 点',N,'抹过',int((k>.5).sum()));return P[ids],n[ids],pc[ids],who
def street(D,X,Z):
    """镜头旁边路缘石的走向"""
    info=json.loads((D/'streets.json').read_text());sm=0j
    for i,rows in enumerate(info['streams']):
        with (D/f'streets{i:02}.bin').open('rb') as fp:
            for name,ref in rows:
                v=rd(fp).reshape(-1,3,3);rd(fp,False);rd(fp,False);rd(fp,False)
                if name!='Kerb':continue
                e=(v[:,[1,2,0]]-v)[...,[0,2]].reshape(-1,2);m=((v[:,[1,2,0]]+v)/2)[...,[0,2]].reshape(-1,2);k=np.hypot(*(m-[X,Z]).T)<16;z=e[k,0]+1j*e[k,1];sm+=(z**2*np.abs(z)).sum()
    return np.angle(sm)/2
def one(a):
    global ANG
    town,(X,Z)=a;hills=[];ANG=street(ROOT/'town'/town,X,Z);print(town,'街的方向',round(np.degrees(ANG)));idx={};blob=[];pos=0;extra=[];D=ROOT/'town'/town
    for lay in ('streets','houses','yards','fixtures','earth','ornaments'):
        j=D/(lay+'.json')
        if not j.exists():continue
        info=json.loads(j.read_text());
        for i,rows in enumerate(info['streams']):
            p=D/f'{lay}{i:02}.bin';rel=p.relative_to(ROOT).as_posix()
            with p.open('rb') as fp:
                for name,ref in rows:
                    off=fp.tell();v=rd(fp);
                    x=v.reshape(-1,3);mid=(x.min(0)+x.max(0))/2
                    near=name in KEEP and ((abs(x[:,0]-X)<R)&(abs(x[:,2]-Z)<R)).any()
                    n=rd(fp,near);cc=rd(fp,near);rd(fp,False)
                    e=idx.setdefault(rel,{})
                    if not near:continue
                    if name=='Foothills':continue
                    if town=='snow' and (name=='SnowDrift' and lay=='earth' or name=='SandRoad' and lay in('earth','streets') and cc.reshape(-1,4)[:,0].mean()>.85):
                        hills.append((e,off,ref,x.reshape(-1,3,3),cc,hash((lay,name,round(float(cc.reshape(-1,4)[:,0].mean())*50)))%997));continue
                    if town=='snow' and name=='Stone' and lay!='houses':
                        C=cc.reshape(-1,3,4)[:,0];sn=(C[:,:3].min(1)>.84)&(C[:,2]>C[:,0])
                        if sn.any():
                            hills.append((e,off,ref,x.reshape(-1,3,3)[sn],cc.reshape(-1,3,4)[sn],998))
                            k=~sn;V=x.reshape(-1,3,3)[k];NN=n.reshape(-1,3,3)[k];CC=cc.reshape(-1,3,4)[k];e[off]=[]
                            if k.any():
                                a=attrs(name,V,NN,CC).reshape(-1,10);e[off]=[[name,pos,len(a),ref,len(extra)]];extra.append(V.astype('<f4').tobytes()+NN.astype('<f4').tobytes()+CC.astype('<f4').tobytes());blob.append(a.astype('<f4').tobytes());pos+=len(a)
                            continue
                    a=attrs(name,x.reshape(-1,3,3),n.reshape(-1,3,3),cc).reshape(-1,10)
                    if False:
                        V,NN,CC=x.reshape(-1,3,3),n.reshape(-1,3,3),cc.reshape(-1,3,4);k=WALL.copy();e[off]=[]
                        for nm,q in(('Timber',~k),('Walls',k)):
                            if not q.any():continue
                            a=attrs(nm,V[q],NN[q],CC[q]).reshape(-1,10);e[off].append([nm,pos,len(a),ref,len(extra)]);extra.append(V[q].astype('<f4').tobytes()+NN[q].astype('<f4').tobytes()+CC[q].astype('<f4').tobytes());blob.append(a.astype('<f4').tobytes());pos+=len(a)
                        continue
                    e[off]=[[name,pos,len(a),ref]];blob.append(a.astype('<f4').tobytes());pos+=len(a)
    if hills:
        cnt=[len(h[3]) for h in hills];V,NN,CC,who=snow(np.concatenate([h[3] for h in hills]),np.concatenate([h[4].reshape(-1,4) for h in hills]),np.repeat(np.arange(len(hills)),cnt),(X,Z),np.array([h[5] for h in hills]))
        for i,(e,off,ref,*_) in enumerate(hills):
            k=who==i;a=attrs('SnowDrift',V[k],NN[k]).reshape(-1,10);e.setdefault(off,[]).append(['SnowDrift',pos,len(a),ref,len(extra)]);extra.append(V[k].astype('<f4').tobytes()+NN[k].astype('<f4').tobytes()+CC[k].astype('<f4').tobytes());blob.append(a.astype('<f4').tobytes());pos+=len(a)
    print(town,pos,len(hills),flush=True)
    return idx,blob,pos,extra
from multiprocessing import Pool
idx={};blob=[];pos=0;extra=[]
with Pool(2) as p:
    for i,b,n_,x in p.map(one,list(T.items())):
        for e in i.values():
            for r in sum(e.values(),[]):
                r[1]+=pos
                if len(r)>4:r[4]+=len(extra)
        idx.update(i);blob+=b;pos+=n_;extra+=x
at=pos*40;offs=[]
for b in extra:offs.append(at);at+=len(b)
for e in idx.values():
    for r in sum(e.values(),[]):
        if len(r)>4:r[4]=offs[r[4]]
blob+=extra
(ROOT/'look/finish.bin').write_bytes(b''.join(blob));json.dump(idx,open(ROOT/'look/finish.json','w'))

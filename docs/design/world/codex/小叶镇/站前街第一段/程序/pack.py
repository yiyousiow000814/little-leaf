# .npz → 给 Godot 打包的中间文件：坐标换成 x 右、y 上、z 朝街；颜色开方存（8 位够用）；发光的放 uv2.y
import numpy as np,glob,sys,os
ids=(17655,17654,17653,17652,17651,17657,17656,17448,17449,17450,17451,17452)
L={}
for i in ids:
    for k,n in(('f','front'),('back','back'),('g','goods'),('l','leaves'),('awn','awning'),('glass','glass'),('door','door'),('doorglass','doorglass')):
        if os.path.exists(f'out/{k}{i}.npz'):L[f'{i}_{n}']=f'out/{k}{i}.npz'
L['17448_steam']='out/steam17448.npz'
for k in('S','N','S2','N2','N3'):L['paving_'+k]=f'out/paving{k}.npz';L['joint_'+k]=f'out/sand{k}.npz'
for k in('leaves','flowers','curtain','dark'):L['window_'+k]=f'out/{k}.npz'
L['tree_pit']='out/pit.npz'
for f in glob.glob('pack/*.raw'):os.remove(f)
for n,f in L.items():
    d=np.load(f);m=len(d['v']);fc=n.endswith('_front') or n.endswith('_door')
    sw=lambda a:(np.asarray(a,'f').reshape(m//3,3,-1)[:,[0,2,1]] if fc else np.asarray(a,'f').reshape(m//3,3,-1)).reshape(m,-1)
    v,no,uv,c=(sw(d[k]) for k in('v','n','uv','c'));u2=sw(d['u2']) if 'u2' in d else np.zeros((m,2),'f')
    ax=lambda a:np.c_[a[:,0],a[:,2],-a[:,1]]
    if not n.endswith('steam') and not n.endswith('glass'):
        k=c[:,:3].max(1);hot=k>1.6 if n.endswith('goods') else np.zeros(m,bool);c=c.copy();u2=u2.copy();u2[hot,1]=k[hot];c[hot,:3]/=k[hot,None];c[:,:3]=np.sqrt(np.clip(c[:,:3],0,1));c[:,3]=np.clip(c[:,3],0,1)
    if n.endswith('glass'):u2=c[:,:2].copy();c=np.c_[c[:,2:4],np.zeros((m,1)),np.ones((m,1))]
    open(f'pack/{n}.raw','wb').write(np.int32(m).tobytes()+b''.join(np.ascontiguousarray(a,'<f4').tobytes() for a in(ax(v),ax(no),uv,c,u2)))
for i in range(3):
    for k in('wood','leaf'):
        b=open(f'/tmp/w/out/tree{i}_{k}.mesh','rb').read();m=int(np.frombuffer(b[:4],'<i4')[0]);p=4;q=[]
        for w in(3,3,2,4):q.append(np.frombuffer(b[p:p+m*w*4],'<f4').reshape(m,w));p+=m*w*4
        v,no,uv,c=q;c=c.copy();c[:,:3]=np.sqrt(np.clip(c[:,:3],0,1));ax=lambda a:np.c_[a[:,0],a[:,2],-a[:,1]]
        open(f'pack/tree{i}_{k}.raw','wb').write(np.int32(m).tobytes()+b''.join(np.ascontiguousarray(a,'<f4').tobytes() for a in(ax(v),ax(no),uv,c,np.zeros((m,2),'f'))))
print(len(L))

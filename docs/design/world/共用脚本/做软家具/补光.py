# python3 补光.py 旧夹 新夹 [名字…]   旧款里会发光的灯、透明的玻璃和纱、金属，重做后把这些特性补回去（近看和 _远 都补）。只印：补了几件、对不上的
import sys,os,json,struct;from 软的 import *
def J(f): b=open(f,'rb').read();n=struct.unpack('<I',b[12:16])[0];return json.loads(b[20:20+n]),bytearray(b[28+n:])
def order(j):
    O=[]
    def walk(i):
        q=j['nodes'][i]
        if 'mesh' in q: O.extend(j['materials'][p['material']] if 'material' in p else {} for p in j['meshes'][q['mesh']]['primitives'])
        for k in q.get('children',[]): walk(k)
    for i in j['scenes'][j.get('scene',0)]['nodes']: walk(i)
    return O
def sp(m):
    p=m.get('pbrMetallicRoughness',{});o={k:m[k] for k in('alphaMode','alphaCutoff','emissiveFactor') if k in m and m[k]!='OPAQUE'}
    if 'KHR_materials_emissive_strength' in m.get('extensions',{}): o['extensions']={'KHR_materials_emissive_strength':m['extensions']['KHR_materials_emissive_strength']}
    a=p.get('baseColorFactor',[1]*4)[3]
    if a<1: o['a']=a
    if p.get('metallicFactor',0)>.05 and p.get('metallicFactor',1)<1.01 and 'metallicFactor' in p: o['met']=p['metallicFactor'];o['ro']=p.get('roughnessFactor',1)
    return o
def comps(V,F):
    _,inv=np.unique(np.round(V,4),axis=0,return_inverse=True);G=inv.ravel()[F];n=G.max()+1;l=np.arange(n)
    while True:
        m=l[G].min(1);q=l.copy();[np.minimum.at(q,G[:,k],m) for k in range(3)];q=q[q]
        if (q==l).all(): break
        l=q
    return [V[F[l[G[:,0]]==c]].reshape(-1,3) for c in np.unique(l[G[:,0]])]
def main(old,new,far=False):
    jo,_=J(old);M=order(jo);L=load(old);assert len(M)==len(L);S=[(sp(m),l) for m,l in zip(M,L) if sp(m)]
    if not S: return None
    j,B=J(new);done=0;miss=[];acc=j['accessors'];bv=j['bufferViews']
    def get(i): a=acc[i];v=bv[a['bufferView']];o=v.get('byteOffset',0)+a.get('byteOffset',0);c={'SCALAR':1,'VEC3':3}[a['type']];return np.frombuffer(bytes(B[o:o+a['count']*c*{5123:2,5125:4,5126:4}[a['componentType']]]),{5123:'u2',5125:'u4',5126:'f4'}[a['componentType']]).reshape(-1,c)
    for s,(V,F,N,U,t,sz,c) in S:
        done_at=0
        u=os.path.basename(t) if isinstance(t,str) else None;hit=0;Q=comps(V,F);K=set(map(tuple,np.round(V*1000).astype(int).tolist()))
        P=j['meshes'][0]['primitives']
        for p,tol in [(p,e) for e in ((.008,.025,.06) if far else (0,.025,.06)) for p in list(P)]:
            if hit and tol>done_at: break
            done_at=tol;BB=[(q.min(0)-tol,q.max(0)+tol) for q in Q]
            m=j['materials'][p['material']];b=m['pbrMetallicRoughness'];ti=b.get('baseColorTexture');uu=os.path.basename(j['images'][j['textures'][ti['index']]['source']]['uri']) if ti else None
            if uu!=u or m.get('_'): continue
            x=get(p['attributes']['POSITION']);x=np.c_[x[:,0],-x[:,2],x[:,1]];I=get(p['indices']).reshape(-1,3).astype(int)
            if not tol:
                r=np.round(x*1000).astype(int);ok=np.zeros(len(x),bool)
                for d in np.stack(np.meshgrid(*[(-1,0,1)]*3),-1).reshape(-1,3): ok|=np.array([tuple(q) in K for q in (r+d).tolist()])
                k=ok[I].all(1)
            else:
                cf=b.get('baseColorFactor',[1]*4);cc=load_col(M,s);k=np.zeros(len(I),bool)
                for lo,hi in BB: k|=((x>lo)&(x<hi)).all(1)[I].all(1)
                want=s['_c'];k&=np.abs(np.array(cf[:3])-want).max()<.03
            if not k.any(): continue
            hit+=int(k.sum());nm=json.loads(json.dumps(m));nb=nm['pbrMetallicRoughness']
            for q in('alphaMode','alphaCutoff','emissiveFactor','extensions'):
                if q in s: nm[q]=s[q]
            if 'a' in s: nb['baseColorFactor']=[*nb.get('baseColorFactor',[1,1,1])[:3],s['a']]
            if 'met' in s: nb['metallicFactor'],nb['roughnessFactor']=s['met'],s['ro']
            nm['_']=1;j['materials'].append(nm);mi=len(j['materials'])-1
            def put(a):
                B.extend(b'\0'*(-len(B)%4));a=a.reshape(-1).astype('u4');bv.append(dict(buffer=0,byteOffset=len(B),byteLength=a.nbytes,target=34963));B.extend(a.tobytes());acc.append(dict(bufferView=len(bv)-1,componentType=5125,count=len(a),type='SCALAR'));return len(acc)-1
            if k.all(): p['material']=mi
            else: p2=dict(attributes=p['attributes'],indices=put(I[k]),material=mi);p['indices']=put(I[~k]);P.append(p2)
        done+=hit>0
        if not hit: miss.append('%s%s %s'%(json.dumps({k:v for k,v in s.items() if k in('a','met','emissiveFactor')})[:60],np.round((V.min(0)+V.max(0))/2,2).tolist(),len(F)))
    for m in j['materials']: m.pop('_',None)
    if any('extensions' in m for m in j['materials']): j['extensionsUsed']=sorted(set(j.get('extensionsUsed',[]))|{'KHR_materials_emissive_strength'})
    # 没人用的料留着不碍事；长度补齐
    B.extend(b'\0'*(-len(B)%4));j['buffers'][0]['byteLength']=len(B);t=json.dumps(j,ensure_ascii=False,separators=(',',':')).encode();t+=b' '*(-len(t)%4);open(new,'wb').write(struct.pack('<4sIIII',b'glTF',2,28+len(t)+len(B),len(t),0x4E4F534A)+t+struct.pack('<II',len(B),0x004E4942)+bytes(B));return done,len(S),miss
def load_col(M,s): return s.setdefault('_c',next(np.array(m.get('pbrMetallicRoughness',{}).get('baseColorFactor',[1]*4)[:3]) for m in M if sp(m)=={k:v for k,v in s.items() if k!='_c'}))
if __name__=='__main__':
    o,n,*N=sys.argv[1:];N=N or sorted(f[:-4] for f in os.listdir(n) if f.endswith('.glb') and not f.endswith('_远.glb'));z=0
    for a in N:
        for e in('','_远'):
            if os.path.exists(f'{n}/{a}{e}.glb'):
                r=main(f'{o}/{a}.glb',f'{n}/{a}{e}.glb',bool(e))
                if r: z+=1;r[2] and print('对不上',a+e,r[0],'/',r[1],r[2][:3])
    print('补了',z,'个文件')

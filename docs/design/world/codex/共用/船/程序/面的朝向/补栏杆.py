"""把参考那一份里新封口的栏杆，接到已经转好面的渡轮和小渡轮上（近、中两档）。python3 补栏杆.py 参考夹子 转好的夹子"""
import sys,json,struct;import numpy as np;from importlib import import_module;sys.path.insert(0,__file__.rsplit('/',1)[0]);M=import_module('转面')
BOX={'共用_渡轮':[((8.6,5.45,-4.2),(8.8,6.65,4.2)),((1.3,8.1,-3.65),(1.5,9.3,-2.3)),((1.3,8.1,2.3),(1.5,9.3,3.65))],'共用_小渡轮':[((.9,3.95,-2.25),(1.1,5.1,-1.4)),((.9,3.95,1.4),(1.1,5.1,2.25))]}
for b,bx in BOX.items():
    jr,Br=M.load(f'{sys.argv[1]}/{b}.glb');got=[]
    for i,(t,l) in M.nodes(jr).items():
        if l!='近' or jr['nodes'][i]['name']!='船身':continue
        for q in jr['meshes'][jr['nodes'][i]['mesh']]['primitives']:
            if jr['materials'][q['material']]['name']!='paint':continue
            at={k:M.acc(jr,Br,v) for k,v in q['attributes'].items()};ix=M.acc(jr,Br,q['indices'])[:,0].reshape(-1,3);P=at['POSITION'][ix]+t
            k=np.zeros(len(ix),bool)
            for lo,hi in bx:k|=((P>=lo)&(P<=hi)).all((1,2))
            got.append({a:v[ix[k].ravel()] for a,v in at.items()})
    p=f'{sys.argv[2]}/{b}.glb';j,B=M.load(p);B=bytearray(B)
    def put(a):
        while len(B)%4:B.append(0)
        j['bufferViews'].append({'buffer':0,'byteOffset':len(B),'byteLength':a.nbytes});B.extend(a.tobytes());return len(j['bufferViews'])-1
    pm=next(i for i,m in enumerate(j['materials']) if m['name']=='paint')
    for l0 in('近','中'):
        for i,(t,l) in M.nodes(j).items():
            n=j['nodes'][i]
            if l!=l0 or not n['name'].startswith('船身'):continue
            qs=j['meshes'][n['mesh']]['primitives'];c=0
            for g in got:
                q=next(x for x in qs if j['materials'][x['material']]['name']=='paint' and set(x['attributes'])==set(g) and 'baseColorTexture' not in j['materials'][x['material']].get('pbrMetallicRoughness',{}))
                if len(g['POSITION'])==0:continue
                base=j['accessors'][q['attributes']['POSITION']]['count'];ix=M.acc(j,B,q['indices'])[:,0].astype('i8')
                for a,v in g.items():
                    o=j['accessors'][q['attributes'][a]];w=np.vstack([M.acc(j,B,q['attributes'][a]),v.astype(M.CT[o['componentType']])]);w=np.ascontiguousarray(w);e={k:x for k,x in o.items() if k not in('byteOffset',)};e.update(bufferView=put(w),count=len(w))
                    if a=='POSITION':e.update(min=w.min(0).tolist(),max=w.max(0).tolist())
                    j['accessors'].append(e);q['attributes'][a]=len(j['accessors'])-1
                I=np.r_[ix,np.arange(len(g['POSITION']))+base].astype('<u4');j['accessors'].append({'bufferView':put(I),'componentType':5125,'count':len(I),'type':'SCALAR'});q['indices']=len(j['accessors'])-1;c+=len(g['POSITION'])//3
            print(b,l0,n['name'],'加',c)
    # 不再用的数据丢掉
    use=sorted({x for m in j['meshes'] for q in m['primitives'] for x in[*q['attributes'].values(),q['indices']]});o=bytearray();bv=[];ac=[];mp={}
    def cp(v):
        v=j['bufferViews'][v]
        while len(o)%4:o.append(0)
        e=dict(v,byteOffset=len(o));o.extend(B[v.get('byteOffset',0):v.get('byteOffset',0)+v['byteLength']]);bv.append(e);return len(bv)-1
    for x in use:ac.append(dict(j['accessors'][x],bufferView=cp(j['accessors'][x]['bufferView'])));mp[x]=len(ac)-1
    for im in j.get('images',[]):im['bufferView']=cp(im['bufferView'])
    for m in j['meshes']:
        for q in m['primitives']:q['attributes']={k:mp[v] for k,v in q['attributes'].items()};q['indices']=mp[q['indices']]
    while len(o)%4:o.append(0)
    j['accessors']=ac;j['bufferViews']=bv;j['buffers']=[{'byteLength':len(o)}];h=json.dumps(j,ensure_ascii=False,separators=(',',':')).encode();h+=b' '*(-len(h)%4)
    open(p,'wb').write(struct.pack('<III',0x46546C67,2,28+len(h)+len(o))+struct.pack('<II',len(h),0x4E4F534A)+h+struct.pack('<II',len(o),0x4E4942)+bytes(o))

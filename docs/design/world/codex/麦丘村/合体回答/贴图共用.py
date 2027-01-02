#!/usr/bin/env python3
"""贴图共用：把一批 .glb 里面各存一份的同样贴图，改成都指向同一个文件夹。画面一点不变，只是不再重复占内存。
用法：python3 贴图共用.py <Godot 项目根文件夹> <放贴图的文件夹，相对根> <要改的文件夹或 glb> [...]
先按内容（md5）认同一张图；同名不同内容的自动加后缀。改完会再读一次每个 glb，查网格数据一个字节都没变。"""
import sys,os,json,struct,hashlib
def rd(p):
    b=open(p,'rb').read();n=struct.unpack_from('<I',b,12)[0];return json.loads(b[20:20+n]),b[28+n:28+n+struct.unpack_from('<I',b,20+n)[0]]
def main(root,tex,items):
    root=os.path.abspath(root);td=os.path.join(root,tex);os.makedirs(td,exist_ok=True);names={};used={}
    for x in os.listdir(td):
        if x.endswith(('.png','.jpg')):h=hashlib.md5(open(os.path.join(td,x),'rb').read()).hexdigest();names[h]=x;used[x]=h
    fs=[]
    for i in items:
        i=os.path.join(root,i)
        fs+=[i] if i.endswith('.glb') else [os.path.join(r,x) for r,_,f in os.walk(i) for x in f if x.endswith('.glb')]
    cnt=before=after=0
    for p in sorted(fs):
        j,bin_=rd(p);before+=os.path.getsize(p)
        bvs=j.get('bufferViews',[]);dead=set()
        for im in j.get('images',[]):
            if 'bufferView' not in im:continue
            k=im['bufferView'];v=bvs[k];d=bin_[v.get('byteOffset',0):v.get('byteOffset',0)+v['byteLength']];h=hashlib.md5(d).hexdigest()
            if h not in names:
                e={'image/png':'.png','image/jpeg':'.jpg'}[im['mimeType']];s=im.get('name') or 'tex';s=os.path.splitext(s)[0];nm=s+e;q=2
                while nm in used:nm='%s_%d%s'%(s,q,e);q+=1
                open(os.path.join(td,nm),'wb').write(d);names[h]=nm;used[nm]=h
            im.pop('bufferView');im.pop('mimeType',None);im['uri']=os.path.relpath(os.path.join(td,names[h]),os.path.dirname(p)).replace(os.sep,'/');dead.add(k);cnt+=1
        if not dead:after+=os.path.getsize(p);continue
        nb=bytearray();mp={};nv=[];chk=[]
        for k,v in enumerate(bvs):
            if k in dead:continue
            o=v.get('byteOffset',0);d=bin_[o:o+v['byteLength']]
            nb+=b'\0'*(-len(nb)%4);v=dict(v,byteOffset=len(nb));nb+=d;mp[k]=len(nv);nv.append(v);chk.append(hashlib.md5(d).digest())
        def fix(o):
            if isinstance(o,dict):
                for a,b in o.items():
                    if a=='bufferView':o[a]=mp[b]
                    else:fix(b)
            elif isinstance(o,list):
                for b in o:fix(b)
        j['bufferViews']=[];fix(j);j['bufferViews']=nv;nb+=b'\0'*(-len(nb)%4);j['buffers'][0]['byteLength']=len(nb)
        t=json.dumps(j,ensure_ascii=False,separators=(',',':')).encode();t+=b' '*(-len(t)%4)
        open(p,'wb').write(struct.pack('<4sII',b'glTF',2,28+len(t)+len(nb))+struct.pack('<I4s',len(t),b'JSON')+t+struct.pack('<I4s',len(nb),b'BIN\0')+nb)
        j2,b2=rd(p);assert [hashlib.md5(b2[v['byteOffset']:v['byteOffset']+v['byteLength']]).digest() for v in j2['bufferViews']]==chk,p
        after+=os.path.getsize(p)
    print('改了 %d 处贴图，现在共用 %d 张；glb 合计 %.1f MB → %.1f MB'%(cnt,len(used),before/1e6,after/1e6))
if __name__=='__main__':main(sys.argv[1],sys.argv[2],sys.argv[3:])

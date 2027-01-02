# 把 换色 的东西按固定颜色烤成家具，或者换掉家具里的一块。python3 换色件进家具.py <家具夹> <东西夹>
import sys,io;import os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from 换火苗 import *
from PIL import Image
D,IT=sys.argv[1].rstrip('/')+'/',sys.argv[2].rstrip('/')+'/'
s2l=lambda c:np.where(c<=.04045,c/12.92,((c+.055)/1.055)**2.4)
hx=lambda s:np.array([int(s[i:i+2],16)/255 for i in(1,3,5)])
def bake(item,cs):
    "→ [(P,N,U,I,材料)]，P 是模型自己的坐标（y 向上）"
    j,B=read(IT+item+'.glb');W=mats(j);cs=[hx(c) if isinstance(c,str) else np.array(c) for c in cs];out=[]
    for ni,n in enumerate(j['nodes']):
        if 'mesh' not in n: continue
        for p in j['meshes'][n['mesh']]['primitives']:
            a=p['attributes'];m=j['materials'][p['material']];nm=m['name'];P=acc(j,B,a['POSITION']).astype(float)@W[ni][:3,:3].T+W[ni][:3,3];N=acc(j,B,a['NORMAL']).astype(float);U=acc(j,B,a['TEXCOORD_0']).astype(float);I=acc(j,B,p['indices']).astype(int).reshape(-1,3);ro=m['pbrMetallicRoughness'].get('roughnessFactor',.6)
            if '换图' in nm:
                w=np.asarray(Image.open(IT+item+'_t0_权.png').convert('RGB').resize((128,128)))/255;A=np.clip((w[...,:1]*cs[0]+w[...,1:2]*cs[1]+w[...,2:3]*cs[2])*1.275,0,1);b=io.BytesIO();Image.fromarray((A*255).astype('u1')).save(b,'PNG');out.append((P,N,U,I,{'名':'布','图':b.getvalue(),'糙':.95}))
            elif '图' in nm: continue
            else:
                C=acc(j,B,a['COLOR_0']).astype(float)[:,:3];ct=j['accessors'][a['COLOR_0']]['componentType'];C=C/(255 if ct==5121 else 65535 if ct==5123 else 1);k=np.round(U[:,0]).astype(int)
                F=C.copy()
                for q in(1,2,3): z=k==q;F[z]=s2l(np.clip(cs[q-1][None]*U[z,1:2],0,1))
                key=np.round(F[I[:,0]],3)
                for c in np.unique(key,axis=0):
                    z=(key==c).all(1);g=np.unique(I[z]);mp=np.zeros(len(P),int);mp[g]=np.arange(len(g));out.append((P[g],N[g],U[g],mp[I[z]],{'名':'玻璃' if '透明' in nm else '漆','色':c.tolist(),'糙':ro,'透':'透明' in nm,'亮':'发光' in nm}))
    return pal(out)
def pal(parts):
    "不透明的漆色合成一块：一张小色板图，少画几次"
    A=[p for p in parts if p[4]['名']=='漆' and not p[4].get('亮')];R=[p for p in parts if not any(p is a for a in A)]
    if len(A)<2: return parts
    n=len(A);w=16;im=np.zeros((16,w*n,3));P=[];N=[];U=[];I=[];o=0
    for i,(p,q,_,f,m) in enumerate(A):
        c=np.array(m['色']);im[:,i*w:i*w+w]=np.where(c<=.0031308,c*12.92,1.055*np.clip(c,1e-9,1)**(1/2.4)-.055);P.append(p);N.append(q);U.append(np.tile([(i+.5)/n,.5],(len(p),1)));I.append(f+o);o+=len(p)
    b=io.BytesIO();Image.fromarray((im*255).round().astype('u1')).save(b,'PNG');return R+[(np.concatenate(P),np.concatenate(N),np.concatenate(U),np.concatenate(I),{'名':'漆','图':b.getvalue(),'糙':.55})]
class G:
    def __init__(s,f=None):
        if f: s.j,b=read(f);s.B=bytearray(b[:s.j['buffers'][0]['byteLength']])
        else: s.j={'asset':{'version':'2.0','generator':'换色件进家具.py'},'scene':0,'scenes':[{'nodes':[]}],'nodes':[],'meshes':[],'materials':[],'accessors':[],'bufferViews':[],'buffers':[{'byteLength':0}]};s.B=bytearray()
    def view(s,b,tgt=None):
        while len(s.B)%4: s.B.append(0)
        v={'buffer':0,'byteOffset':len(s.B),'byteLength':len(b)}
        if tgt: v['target']=tgt
        s.B.extend(b);s.j['bufferViews'].append(v);return len(s.j['bufferViews'])-1
    def put(s,A,ty,ct,tgt,mm=0):
        a={'bufferView':s.view(A.tobytes(),tgt),'componentType':ct,'count':A.size if ty=='SCALAR' else len(A),'type':ty}
        if mm: a['min']=A.min(0).tolist();a['max']=A.max(0).tolist()
        s.j['accessors'].append(a);return len(s.j['accessors'])-1
    def add(s,parts,name,at=(0,0,0),rot=0,sc=1.):
        c,q=np.cos(rot),np.sin(rot);R=np.array([[c,0,q],[0,1,0],[-q,0,c]]);pr=[]
        for P,N,U,I,m in parts:
            M={'name':m['名'],'pbrMetallicRoughness':{'metallicFactor':0,'roughnessFactor':m['糙']}};pb=M['pbrMetallicRoughness']
            if '图' in m:
                s.j.setdefault('images',[]).append({'bufferView':s.view(m['图']),'mimeType':'image/png','name':'布'});s.j.setdefault('samplers',[]).append({});s.j.setdefault('textures',[]).append({'source':len(s.j['images'])-1,'sampler':len(s.j['samplers'])-1});pb['baseColorTexture']={'index':len(s.j['textures'])-1}
            else: pb['baseColorFactor']=[*m['色'],.22 if m['透'] else 1]
            if m.get('透'): M['alphaMode']='BLEND'
            if m.get('亮'): M['emissiveFactor']=m['色']
            if m.get('亮图'): M['emissiveTexture']={'index':pb['baseColorTexture']['index']};M['emissiveFactor']=[.8,.8,.8];pb['baseColorFactor']=[.45,.45,.45,1]
            s.j['materials'].append(M);at_={'POSITION':s.put((P@R.T*sc+at).astype('f4'),'VEC3',5126,34962,1),'NORMAL':s.put((N@R.T).astype('f4'),'VEC3',5126,34962)}
            if '图' in m: at_['TEXCOORD_0']=s.put(U.astype('f4'),'VEC2',5126,34962)
            pr.append({'attributes':at_,'indices':s.put(I.astype('u2').ravel(),'SCALAR',5123,34963),'material':len(s.j['materials'])-1,'mode':4})
        s.j['meshes'].append({'name':name,'primitives':pr});s.j['nodes'].append({'name':name,'mesh':len(s.j['meshes'])-1});s.j['scenes'][0]['nodes'].append(len(s.j['nodes'])-1)
    def cut(s,boxes):
        "整块落在盒子里的面拿掉"
        j=s.j;W=mats(j);n0=0
        for ni,n in enumerate(j['nodes']):
            if 'mesh' not in n: continue
            for p in j['meshes'][n['mesh']]['primitives']:
                V=acc(j,s.B,p['attributes']['POSITION']).astype(float)@W[ni][:3,:3].T+W[ni][:3,3];I=acc(j,s.B,p['indices']).astype(int).reshape(-1,3) if 'indices' in p else np.arange(len(V)).reshape(-1,3);k=np.ones(len(I),bool)
                for lo,hi in boxes: k&=~((V[I]>=np.array(lo)-.002)&(V[I]<=np.array(hi)+.002)).all((1,2))
                n0+=int((~k).sum());p['_d']=not k.any()
                if k.any() and not k.all(): p['indices']=s.put(I[k].astype('u4').ravel(),'SCALAR',5125,34963)
        for m in j['meshes']: m['primitives']=[p for p in m['primitives'] if not p.pop('_d',False)]
        dead=[i for i,m in enumerate(j['meshes']) if not m['primitives']]
        for n in j['nodes']:
            if n.get('mesh') in dead: n.pop('mesh')
            elif 'mesh' in n: n['mesh']-=sum(d<n['mesh'] for d in dead)
        j['meshes']=[m for i,m in enumerate(j['meshes']) if i not in dead];return n0
    def save(s,f): write(f,s.j,s.B)
if __name__=='__main__':
    V={'A':'#5f9490','B':'#c8765a','C':'#d9a94e'};n=0
    import glob as gl
    for f in sorted(gl.glob(D+'收音机柜_*.glb')+gl.glob(D+'唱机柜_*.glb')):
        b=os.path.basename(f);j,B=read(f);m=j['materials'][0]['pbrMetallicRoughness']
        if b.startswith('唱机柜') and j['asset'].get('generator')=='换色件进家具.py': continue
        if 'baseColorTexture' not in m: continue
        im=j['images'][j['textures'][m['baseColorTexture']['index']]['source']]
        raw=D+im['uri'] if 'uri' in im else io.BytesIO(bytes(B[j['bufferViews'][im['bufferView']].get('byteOffset',0):][:j['bufferViews'][im['bufferView']]['byteLength']]));w=np.asarray(Image.open(raw).convert('RGB')).reshape(-1,3).mean(0)/255*np.array([1,1,1]);w=np.clip(w*1.12,0,1)
        g=G();g.add(bake('地_音响柜_宽' if b.startswith('唱') else '地_音响柜_音箱在右',[V[b.split('_')[1][0]],'#efe6d4',w]),b[:-4]);g.save(f);n+=1
    for b,box,at,it,c,rot in(('窗边的高背椅和收音机',[((.23,.69 if 0 else .549,-.09),(.465,.705,.045)),((.44,.69,-.055),(.49,.96,-.03))],(.35,.55,-.025),'台_布面音箱小',['#c8765a','#efe6d4','#8c6444'],0),('窗边的高背椅和收音机_远',[((.23,.549,-.09),(.465,.705,.045)),((.44,.69,-.055),(.49,.96,-.03))],(.35,.55,-.025),None,0,0),
      ('收音机和天线桌',[((.41,.739,-.235),(.69,1.41,-.2)),((-.56,.739,-.26),(-.04,1.11,.03))],(-.30,.74,-.10),'台_布面音箱',['#5f9490','#efe6d4','#8c6444'],.12),('收音机和天线桌@村',[((.41,.739,-.235),(.69,1.41,-.2)),((-.56,.739,-.26),(-.04,1.11,.03))],(-.30,.74,-.10),'台_布面音箱',['#c8765a','#efe6d4','#8c6444'],.12),('拆开的收音机和天线',[((.29,.739,-.225),(.61,1.41,-.2)),((-.53,.739,-.22),(-.09,1.07,.055))],(-.31,.74,-.08),'台_布面音箱',['#d9a94e','#efe6d4','#8c6444'],.12)):
        g=G(D+b+'.glb');k=g.cut(box)
        if not k: print('没有切到',b);continue
        if it: g.add(bake(it,c),'音箱',at,rot)
        else:       # 远看：一个圆角盒就够
            P=np.array([[x,y,z] for x in(-.105,.105) for y in(.0,.14) for z in(-.045,.045)]);Q=[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)];VV=[];NN=[];II=[]
            for q in Q: nn=np.cross(P[q[1]]-P[q[0]],P[q[2]]-P[q[0]]);nn/=np.linalg.norm(nn);o=len(VV);VV+=[P[i] for i in q];NN+=[nn]*4;II+=[(o,o+1,o+2),(o,o+2,o+3)]
            g.add([(np.array(VV),np.array(NN),None,np.array(II),{'名':'漆','色':s2l(hx('#c8765a')).tolist(),'糙':.9,'透':False})],'音箱',at)
        g.save(D+b+'.glb');n+=1
    print('改了',n)

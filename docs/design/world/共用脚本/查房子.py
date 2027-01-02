# python3 查房子.py codex夹 名单.txt 出的.json   全部有装修的房间：有没有小东西正好放在换过的沙发、椅子、坐榻的范围里（高 0.25 到 1.05 米），印总数和每款几处
import sys,re,json,glob,os,collections,math
R=sys.argv[1].rstrip('/')+'/'
def decor():
    for p in sorted(glob.glob(R+'**/装修/**/*.json',recursive=True)):
        q=p[len(R):]
        if not q.startswith('共用/'): yield q.split('/装修')[0],q,json.load(open(p))
def houses(pl):
    out=collections.defaultdict(list)
    for p in glob.glob(R+pl+'/**/*.json',recursive=True):
        q=p[len(R):]
        if '/装修' in q or '三家里面' in q or os.path.getsize(p)<200: continue
        try: d=json.load(open(p))
        except Exception: continue
        def w(o):
            if isinstance(o,dict):
                if isinstance(o.get('编号'),(int,str)) and '里面' in o: out[o['编号']].append((q,o))
                else:
                    for v in o.values(): w(v)
            elif isinstance(o,list):
                for v in o: w(v)
        w(d)
    return out
W=set(open(sys.argv[2]).read().split());H={};n=rn=un=lv=0;hit=collections.defaultdict(list)
def rooms_of(o):
    for i,L in enumerate(o['里面'] if isinstance(o['里面'],list) else [o['里面']]):
        for rr in L.get('房间') or []: yield i,L,rr
    for x in o.get('旁屋') or []:
        if isinstance(x.get('里面'),dict):
            for rr in x['里面'].get('房间') or []: yield 'side',x['里面'],rr
same=lambda a,b:len(a)==4 and all(abs(x-y)<.03 for x,y in zip(a,b))
def rg_(rr):
    if rr.get('范围'): return rr['范围']
    e=rr.get('边') or rr.get('形')
    return [min(p[0] for p in e),min(p[1] for p in e),max(p[0] for p in e),max(p[1] for p in e)] if e else [0]
for pl,q,d in decor():
    if pl not in H: H={pl:houses(pl)}
    for h in d:
        c=sorted(H[pl].get(h['编号'],[]),key=lambda x:('程序' in x[0],x[0]))
        if not c: continue
        for r in h['房间']:
            rn+=1;m=[(L,rr) for i,L,rr in rooms_of(c[0][1]) if rr.get('名')==r['名'] and same(rg_(rr),r.get('范围') or [0])]
            if not m: un+=1;continue
            k=[q for q in m if q[0].get('层')==r['层']];lv+=not k and len(m)>1;L,rr=(k or m)[0];fl=rr.get('家具')
            if fl is None: fl=[f for f in L.get('家具',[]) if f.get('房间')==rr['名']]
            sw=[(z['拿掉'],tuple(z['范围'])) for z in r.get('换椅子') or []]
            for f in fl:
                if f.get('型号') not in W: continue
                if '范围' in f:
                    a=f['范围']
                    if (f['型号'],tuple(a)) in sw: continue
                    inn=lambda x,y:a[0]+.03<x<a[2]-.03 and a[1]+.03<y<a[3]-.03
                elif '心' in f:
                    t=math.radians(f['朝']+90);cs,sn=math.cos(t),math.sin(t);cx,cy=f['心'];inn=lambda x,y:abs((x-cx)*cs+(y-cy)*sn)<f['宽']/2-.03 and abs(-(x-cx)*sn+(y-cy)*cs)<f['深']/2-.03
                else: continue
                n+=1
                for t in r.get('东西',[]):
                    if .25<t[3]+f.get('离地',0)*0<1.05 and t[0][:2] in('台_','挂_','地_') and inn(t[1],t[2]): hit[f['型号']].append((pl,h['编号'],r['名'],t[0],t[3],t[1],t[2],f))
json.dump(hit,open(sys.argv[3],'w'),ensure_ascii=False)
print('房间',rn,'对不上',un,'层不清楚',lv,'换过的椅子沙发',n,'上面放着东西',sum(map(len,hit.values())));print(collections.Counter(re.sub('_[A-Z]','',k) for k,v in hit.items() for _ in v).most_common(20))
for v in list(hit.values())[:6]: print(v[0])

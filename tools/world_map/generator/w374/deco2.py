import json,glob,os,re,math,sys
from collections import Counter
WR='w' in sys.argv
def rd(f):
    s=open(f).read();d=json.loads(s);return d,[h for h in (d.values() if isinstance(d,dict) else d) if isinstance(h,dict) and '编号' in h],s
box={}
for x in json.load(open('共用/装修/东西/清单.json')):
    for k,v in x['文件'].items():box[k]=v['盒']
rot={'前':180,'后':0,'左':90,'右':-90};face={'S':180,'N':0,'W':90,'E':-90}
def houses(root,P,two):
    H={}
    for f in glob.glob(f'{root}/{P}/'+('房子' if two or P.endswith('南角') else '房子设计/房子')+'/*.json'):
        for h in rd(f)[1]:H[h['编号']]=h
    I=H
    if two:
        I={}
        for f in glob.glob(f'{root}/{P}/里面/*.json'):
            for h in rd(f)[1]:I[h['编号']]=h
    return H,I
def wins(h,L):
    e=h['外观'];W=e.get('窗');O=[]
    if not isinstance(W,list):W=[dict(w,层=l['层']) for l in h.get('里面',[]) for w in l.get('窗',[]) or []]
    fl={l['层']:l.get('底') for l in e.get('层',[]) if isinstance(l,dict) and '层' in l}
    for w in W:
        if w.get('层')!=L or '堵' in str(w.get('式','')) or w.get('面') not in ('S','N','W','E') or '中' not in w:continue
        b=w['底']
        if '墙在' in w and L>1:b-=fl.get(L) or 3.0*(L-1)
        at=w.get('墙在')
        if at is None:at={'S':0,'N':h['深'],'W':-h['宽']/2,'E':h['宽']/2}[w['面']]
        O.append((w['面'],w['中'],b,w['宽']*(w.get('并',1) if 0 else 1),w['高'],at))
    return O
def bad(t,W,pad=.03):
    b=box.get(t[0]);
    if not b:return None
    r=((t[4]+180)%360)-180
    for w in W:
        if abs(((r-face[w[0]]+180)%360)-180)>1:continue
        a,c=(t[2],t[1]) if w[0] in 'SN' else (t[1],t[2])
        if abs(a-w[5])>.62:continue
        lo,hi=b[0],b[3]
        if w[0]=='S':lo,hi=-hi,-lo   # 转 180
        if w[0]=='E':pass
        if w[0]=='W':lo,hi=-hi,-lo
        hw=max(abs(b[0]),abs(b[3]))
        if c+hw+pad>w[1]-w[3]/2 and c-hw-pad<w[1]+w[3]/2 and t[3]+b[5]>w[2]-.02 and t[3]+b[2]<w[2]+w[4]+.02:return w
    return None
C=Counter();ex=[]
for f in sorted(glob.glob('/tmp/nw/新窗/*.json')):
    p=os.path.basename(f)[:-5];N=json.load(open(f));P='城外/房子/南角' if p=='南角' else p
    two=os.path.isdir(P+'/里面');H,I=houses('.',P,two);H0,I0=houses('/tmp/oldc',P,two)
    for g in glob.glob(P+'/装修/*.json'):
        d,L,s=rd(g);ch=0
        for a in L:
            i=a['编号'];n=N.get(str(i))
            if not n or i not in H or i not in H0:continue
            for m in n.get('挪动的家具',[]):
                o=m['原来'];q=m['现在']
                b0=None
                for l in I0[i]['里面']:
                    if l['层']==m['层']:
                        for r in l['房间']:
                            for k in r.get('家具',[]):
                                if k['东西']==m['东西'] and k['范围']==o:b0=k.get('背靠')
                dt=(rot[m['背靠']]-rot[b0]) if m.get('背靠') and b0 in rot and m['背靠'] in rot else 0
                cs,sn=round(math.cos(math.radians(dt))),round(math.sin(math.radians(dt)))
                for r in a['房间']:
                    if r['层']!=m['层'] or r['名']!=m['间']:continue
                    for t in r.get('东西',[]):
                        if t[0][:2]=='台_' and o[0]-.02<=t[1]<=o[2]+.02 and o[1]-.02<=t[2]<=o[3]+.02 and not(len(t)>6 and isinstance(t[-1],str) and t[-1]=='#'):
                            x,y=t[1]-(o[0]+o[2])/2,t[2]-(o[1]+o[3])/2
                            t[1]=round((q[0]+q[2])/2+x*cs-y*sn,2);t[2]=round((q[1]+q[3])/2+x*sn+y*cs,2);t[4]=((t[4]+dt+180)%360)-180;t[4]=int(t[4]) if t[4]==int(t[4]) else t[4]
                            C['跟家具走']+=1;ch=1
                    for c in r.get('换椅子',[]):
                        if c['范围']==o:c['范围']=q;C['换椅']+=1;ch=1;m.get('背靠') and c.update(背靠=m['背靠'])
            for r in a['房间']:
                Y=r['层'] if isinstance(r['层'],int) else None
                W=wins(H[i],Y);W0=wins(H0[i],Y);keep=[]
                for t in r.get('东西',[]):
                    if t[0][:2]=='墙_':
                        C['墙上']+=1;w=bad(t,W);w0=bad(t,W0)
                        if w0:C['原来就压窗']+=1
                        if w:
                            C['压窗']+=1
                            if not w0:C['新压窗']+=1
                            # 沿墙挪开
                            ax=2 if w[0] in 'WE' else 1;R=r['范围'];lo,hi=(R[0],R[2]) if ax==1 else (R[1],R[3])
                            ok=0;hw=max(abs(box[t[0]][0]),box[t[0]][3])
                            oth=[z for z in r['东西'] if z is not t and z[0][:2]in('墙_','大_') and abs(z[3-ax]-t[3-ax])<.4]
                            fur=[k['范围']+[k.get('高',1)+k.get('离地',0)] for l in I[i]['里面'] if l['层']==Y for rr in l['房间'] if rr['名']==r['名'] for k in rr.get('家具',[])+(rr.get('墙上') or []) if '范围' in k]
                            for st in range(1,60):
                                for sg in(1,-1):
                                    c=round(t[ax]+sg*st*.05,2)
                                    if c-hw<lo+.1 or c+hw>hi-.1:continue
                                    u=list(t);u[ax]=c
                                    if bad(u,W,.08):continue
                                    if any(abs(z[ax]-c)<hw+max(abs(box.get(z[0],[-.3])[0]),.1)+.05 and abs(z[3]-t[3])<.5 for z in oth):continue
                                    fx=u[1],u[2]
                                    if any(k[0]-hw*(ax==1)<fx[0]<k[2]+hw*(ax==1) and k[1]-hw*(ax==2)-.05<fx[1]<k[3]+hw*(ax==2)+.05 and k[4]>t[3]+box[t[0]][2] for k in fur):continue
                                    # 门
                                    e=H[i]['外观'].get('门') or [];
                                    if any(x.get('面')==w[0] and x.get('层',1)==Y and abs(x['中']-c)<x['宽']/2+hw+.05 for x in e):continue
                                    ds=[x for l in I[i]['里面'] if l['层']==Y for x in l.get('内门',[]) or [] if isinstance(x,dict) and '中' in x]
                                    ok=1;break
                                if ok:break
                            if ok:t[:]=u;C['挪开']+=1
                            else:C['拿掉']+=1;ch=1;continue
                            ch=1
                    keep.append(t)
                if '东西' in r:r['东西']=keep
        if ch:
            C['文件']+=1
            if WR:
                rows=s.startswith('[\n');dd=dict(ensure_ascii=False,separators=(',',':'))
                out='[\n'+',\n'.join(json.dumps(x,**dd) for x in d)+'\n]' if rows and isinstance(d,list) else json.dumps(d,**dd)
                if s.endswith('\n'):out+='\n'
                open(g,'w').write(out)
print(C)

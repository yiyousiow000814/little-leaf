src=open('/tmp/wallit.py').read().split("print(C);[print")[0]
exec(src)
from collections import defaultdict
M=defaultdict(list)
for p,i,Y,rn,k,w in E:M[(p,i)].append((Y,rn,k['东西'],k['范围']))
R=Counter()
for p in sorted({a for a,_ in M}):
    P='城外/房子/南角' if p=='南角' else p;two=os.path.isdir(P+'/里面');H,_=houses('.',P,two)
    for f in glob.glob(P+('/里面' if two else '/房子' if p=='南角' else '/房子设计/房子')+'/*.json'):
        d,L,s=rd(f);ch=0
        for h in L:
            for Y,rn,nm,rg in M.get((p,h['编号']),[]):
                l=[l for l in h['里面'] if l['层']==Y][0];r=[r for r in l['房间'] if r['名']==rn and any(k['范围']==rg for k in r.get('墙上') or [])][0]
                W=wins(H[h['编号']],Y);k=[k for k in r['墙上'] if k['范围']==rg and k['东西']==nm][0]
                ax=0 if k['背靠'] in'前后' else 1;R0=r['范围'];wd=rg[ax+2]-rg[ax];ok=0
                mx=.6 if nm=='圆镜子' else 9
                fd=H[h['编号']]['外观'].get('门') or [];fs=fc[k['背靠']]
                for st in range(1,120):
                    for sg in(1,-1):
                        a=rg[ax]+sg*st*.05
                        if st*.05>mx or a<R0[ax]+.1 or a+wd>R0[ax+2]-.1:continue
                        n=list(rg);n[ax]=round(a,2);n[ax+2]=round(a+wd,2);q=dict(k,范围=n)
                        g=list(n);g[ax]-=.06;g[ax+2]+=.06
                        if hit(dict(q,范围=g),W):continue
                        z0=k.get('离地',0)
                        if any(o is not k and o['范围'][0]<g[2]+.02 and o['范围'][2]>g[0]-.02 and o['范围'][1]<g[3]+.02 and o['范围'][3]>g[1]-.02 and o.get('离地',0)+o.get('高',1)>z0 for o in (r['墙上']+(r.get('家具') or [])) if '范围' in o and not(nm=='圆镜子' and o.get('离地') is None)):continue
                        if any(x.get('面')==fs and x.get('层',1)==Y and '中' in x and abs(x['中']-a-wd/2)<(x['宽']+wd)/2+.05 for x in fd):continue
                        if any(isinstance(x,dict) and '在' in x and x.get('向')==('u' if ax==0 else 'v') and abs(x['在']-(rg[1-ax]+rg[3-ax])/2)<.4 and abs(x['中']-a-wd/2)<(x['宽']+wd)/2+.05 for x in l.get('内门') or []):continue
                        ok=1;break
                    if ok:break
                if ok:k['范围']=n;R['挪 '+nm]+=1
                else:r['墙上'].remove(k);R['拿掉 '+nm]+=1
                ch=1
        if ch:
            dd=dict(ensure_ascii=False)
            if json.dumps(d,**dd)!=s and True:pass
            sp={} if json.dumps(json.loads(s),**dd)==s else dict(separators=(',',':'))
            open(f,'w').write(json.dumps(d,**dd,**sp))
print(R)

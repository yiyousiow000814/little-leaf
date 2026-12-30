exec(open('/tmp/deco2.py').read().split("C=Counter();ex=[]")[0])
C=Counter();E=[]
fc={'前':'S','后':'N','左':'W','右':'E'}
def hit(k,W):
    r=k['范围'];s=fc.get(k.get('背靠'))
    for w in W:
        if w[0]!=s:continue
        i=0 if s in'SN' else 1;a={'S':r[1],'N':r[3],'W':r[0],'E':r[2]}[s]
        if abs(a-w[5])>.62:continue
        z=k.get('离地',0)
        if r[i]-.02<w[1]+w[3]/2 and r[i+2]+.02>w[1]-w[3]/2 and z+k.get('高',.5)>w[2] and z<w[2]+w[4]:return w
for f in sorted(glob.glob('/tmp/nw/新窗/*.json')):
    p=os.path.basename(f)[:-5];N=json.load(open(f));P='城外/房子/南角' if p=='南角' else p
    two=os.path.isdir(P+'/里面');H,I=houses('.',P,two);H0,I0=houses('/tmp/oldc',P,two)
    for i in H:
        if str(i) not in N or i not in I:continue
        for l in I[i]['里面']:
            W=wins(H[i],l['层']);W0=wins(H0[i],l['层'])
            for r in l.get('房间',[]):
                for k in (r.get('墙上') or []):
                    if not isinstance(k,dict) or '范围' not in k:continue
                    C['all']+=1
                    w=hit(k,W)
                    if w:C['new '+k['东西'] if not hit(k,W0) else 'old '+k['东西']]+=1;E.append((p,i,l['层'],r['名'],k,w))
print(C);[print(e) for e in E[:5]]

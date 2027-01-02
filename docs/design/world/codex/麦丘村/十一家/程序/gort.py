import json,struct,math,sys,os
HID=sys.argv[1];X=f'/tmp/w/x{HID}/';P=json.load(open(X+'放哪里.json'));D=json.load(open(X+'尺寸.json'));h=[q for q in json.load(open('/tmp/mq/麦丘村.json')) if q['编号']==int(HID)][0];L=[]
W_,DE=h['宽'],h['深'];bl=[q['范围'] for q in h['旁边的块']];u0=min([-W_/2]+[b[0] for b in bl]);u1=max([W_/2]+[b[2] for b in bl]);uc=(u0+u1)/2
DR=[k for k in P if k.startswith('door_M')];H=['house_body','house_roof','door_lamp','window_rooms']+DR
B={}
for k,(n,p,r) in P.items():
    b=open(X+k+'.glb','rb').read();n_=struct.unpack('<I',b[12:16])[0];j=json.loads(b[20:20+n_]);lo=[1e9]*3;hi=[-1e9]*3
    for m in j['meshes']:
        for q in m['primitives']:
            a=j['accessors'][q['attributes']['POSITION']]
            for i in range(3):lo[i]=min(lo[i],a['min'][i]);hi[i]=max(hi[i],a['max'][i])
    a=math.radians(r);x_=[];z_=[]
    for x in(lo[0],hi[0]):
        for z in(lo[2],hi[2]):x_.append(p[0]+x*math.cos(a)+z*math.sin(a));z_.append(p[2]-x*math.sin(a)+z*math.cos(a))
    B[k]=[[min(x_),p[1]+lo[1],min(z_)],[max(x_),p[1]+hi[1],max(z_)]]
json.dump(B,open(X+'bbox.json','w'))
lo_=min(-.95,B['house_body'][0][1]-.05);HH=7.7-lo_;CY=(7.7+lo_)/2
for n,d in(('南','S'),('北','N')):L.append(dict(name='立面_'+n,dir=d,at=[uc,CY,-DE/2],w=u1-u0+2,h=HH,ppm=150,show=H+(['front_steps','stair_rail'] if d=='S' and 'front_steps' in P else [])))
for n,d in(('左','W'),('右','E')):L.append(dict(name='立面_'+n,dir=d,at=[uc,CY,-DE/2],w=DE+2.2,h=HH,ppm=150,show=H))
L.append(dict(name='屋顶平面',dir='T',at=[uc,0,-DE/2],w=u1-u0+1.6,h=DE+1.8,ppm=110,show=['house_roof','house_body']))
L.append(dict(name='带东西',dir='S',at=[uc,3.0,-DE/2],w=u1-u0+2.4,h=9.6,ppm=120,hide=[]))
def ob(k,dirs,px=800):
    lo,hi=B[k];c=[(a+b)/2 for a,b in zip(lo,hi)];s=[b-a for a,b in zip(lo,hi)]
    if k.endswith('up'):c=[lo[0]+.10,c[1],c[2]-s[0]/2];s=[s[2]+.2,s[1],s[0]]   # 上半截在场景里是开着的
    for d in dirs:
        w,h_=(s[0],s[1]) if d in'SN' else (s[2],s[1]) if d in'WE' else (s[0],s[2]);m=max(w,h_);w=max(w*1.08,m*.08);h_=max(h_*1.08,m*.08);L.append(dict(name=f'物_{k}_{d}',dir=d,at=c,w=w,h=h_,ppm=px/m,show=[k],dist=10))
for k in [q for q in ['door_lamp'] if q in B]+list(D['东西']):ob(k,'SET' if k!='door_lamp' else 'SE')
for k in DR:ob(k,'EW' if k.endswith('up') else 'SN')
E=h['外观'];ws=[w for w in D['窗'] if w['面']=='S'];w=ws[0]
def Z(n,at,w_,h_,**k):L.append(dict(dict(name='细_'+n,dir='S',at=at,w=w_,h=h_,ppm=1000/max(w_,h_),show=H),**k))
o=0 if not w.get('块') else bl[w['块']-1][1]
Z('窗',[w['中'],w['底']+w['高']/2,-o],w['宽']+1.3,w['高']+.7)
d=[d for d in D['门'] if d['面']=='S'][0];Z('门',[d['中'],1.5,0],2.9,3.5)
rf=E['屋顶'];Z('檐角',[W_/2-.3,3.05,0],1.9,1.5);Z('脊头',[0 if rf['形']=='两面坡' else W_/2-rf.get('屋脊两头缩进',0)+.1,rf['脊高']-.35,0],1.9,1.5)
json.dump(L,open(f'/tmp/w/ortho{HID}.json','w'),ensure_ascii=False);os.makedirs(f'/tmp/w/ort{HID}',exist_ok=True);print(len(L))

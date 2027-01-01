# 从真实地图资料画平面。 R=load(名字); draw(R,px,box) 返回图和换算
import pickle,math,numpy as np,random
from PIL import Image,ImageDraw,ImageFont,ImageFilter
from shapely.geometry import Point,Polygon,LineString,box
from shapely import affinity
FP='/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc'
def load(n):
    R=pickle.load(open(f'/tmp/t/r_{n}.pkl','rb'));R['name']=n;from shapely.ops import unary_union;R['landu']=unary_union([g.buffer(0) for g,_ in R['海岸线']]).intersection(box(R['box'][0]-400,R['box'][1]-400,R['box'][2]+400,R['box'][3]+400));return R
WATC='#74bfca'
PC=dict(garden='#a3c06c',jgarden='#a9c178',court='#dccfae',pkwalk='#dbcba6',park='#9cc265',walk='#d8c9a6',water='#7cc3cd',tact='#e3c768',lawn='#a5c96d',vegbed='#8d7048',parking='#b9b5ab',pkisle='#9cc265',step='#d9d0ba',quay='#d2c6ac',sandp='#ecdcb0',pier='#b08c5f',sandlot='#ecdcb0',platform='#d9d3c4',deck='#b8946a',green='#9cc265',mole='#cbbfa6',schoolyard='#dcc9a0',sandcourt='#ecdcb0',gravel='#c9bfa8',gravelc='#c9bfa8',site='#d0bd97',slab='#c9c4b8',herb='#93b45f',boardwalk='#bd986c',plaza='#e0d3b6',asphalt='#aca89f',reedbed='#a9b26a',leachpond2='#9db7ae',dvf='#d3c8b0',dvb='#d3c8b0',dvg='#d3c8b0',dvc='#d3c8b0',dvl='#d3c8b0',dvs='#d3c8b0')
PC.update(court_d='#e0cda0',plaza_d='#e3d2a8',stall_k='#dccfae',stall_s='#cfc6b2',stall_g='#c9d09a',stall_b='#cbb8a0',stall_a='#cfc6b2',quarry='#cf9468',quarry2='#c0835a',dvd='#dcc79c',dve='#d3c8b0',dvp='#d5cfdc',paddy='#a8c77c',paddyw='#9cc9b8',paddyg='#96bd66',fr_coco='#a7c06a',fr_cocoy='#b9cc82',reef='#8fcfc6',copra='#d8c090',sandbar='#ecdcb0',knoll='#b3bf78',farm='#b2c673',solarfield='#8c9fb0',vine='#a4bd68',urban=None,riprap='#a9a08e',playground='#e0c78f',yard='#c2b184',shoal='#e6d9ae',meadow='#b4cf74',mossbed='#8fae5a',date1='#b9c274',date2='#b9c274',date3='#b9c274',oasis='#c3c87a',spot='#d3c7a9',veg='#8fae5a',terrace='#e2e0ea',snowlot='#eef3f5',floe='#dcebf2',piste='#f6fafb',ice='#bcdde8')
RC={'人行道石板':'#ddd3bd','步道红砖':'#cc9f80','平石收边':'#cfc7b3','巷子':'#cdbd9b','柏油（大街）':'#a9a69f','石砖':'#d9cba9','柏油（公路）':'#9d9a94'}
TREE=dict(palm=2.6,pine=2.2,round=2.4,pottedtree=.9,orange_t=1.6,bamboo_t=1.4,greens=.9,blooms=.8)
def draw(R,px,bx=None,land='#a9bf74',over=None,skip=set(),extra=(),ss=1,houses=True,objs=True,lines=True):
    x0,y0,x1,y1=bx or R['box'];X=px*ss;W,Hh=int((x1-x0)*X),int((y1-y0)*X);T=lambda P:[((x-x0)*X,(y-y0)*X) for x,y,*_ in P]
    im=Image.new('RGB',(W,Hh),'#59aebd');d=ImageDraw.Draw(im)
    def poly(g,c):
        for p in getattr(g,'geoms',[g]):
            if p.geom_type!='Polygon' or p.is_empty:continue
            if not p.interiors:d.polygon(T(p.exterior.coords),fill=c);continue
            a,b,c1,d1=p.bounds;q=T([(a,b),(c1,d1)]);ox,oy=int(max(0,q[0][0])),int(max(0,q[0][1]));ex,ey=int(min(W,q[1][0]+2)),int(min(Hh,q[1][1]+2))
            if ex<=ox or ey<=oy:continue
            m=Image.new('L',(ex-ox,ey-oy));dm=ImageDraw.Draw(m);sh=lambda r:[(u-ox,v-oy) for u,v in T(r.coords)]
            dm.polygon(sh(p.exterior),fill=255);[dm.polygon(sh(i),fill=0) for i in p.interiors];im.paste(Image.new('RGB',m.size,c),(ox,oy),m)
    # 海：离岸越远越深
    m=Image.new('L',(W//4,Hh//4));dm=ImageDraw.Draw(m)
    for g,_ in R['海岸线']:
        for p in getattr(g,'geoms',[g]):dm.polygon([(u/4,v/4) for u,v in T(p.exterior.coords)],fill=255)
    a=np.array(m)
    if a.min()<255:
        from scipy.ndimage import distance_transform_edt as edt
        k=np.clip(edt(a<128)/(90*X/4),0,1)[...,None];c=np.array([168,214,206])*(1-k)**2+np.array([90,178,192])*2*k*(1-k)+np.array([52,132,166])*k**2;im.paste(Image.fromarray(c.astype('uint8')).resize((W,Hh)))
    for g,_ in R['海岸线']:poly(g.buffer(0).intersection(box(x0-20,y0-20,x1+20,y1+20)).buffer(0),land)
    # 山坡明暗
    h=R['h'];hx,hy=R['h0'];gy,gx=np.gradient(np.maximum(h,0),6.);s=.5+.42*np.tanh((-gx*.7-gy*.7)*1.1);i=Image.fromarray((s*255).astype('uint8'))
    q=[(x0/6-hx),(y0/6-hy),(x1/6-hx),(y1/6-hy)];i=i.transform((W,Hh),Image.EXTENT,q,Image.BICUBIC);land_m=m.resize((W,Hh))
    sh=np.asarray(i).astype('int16')-128;A=np.asarray(im).astype('int16')+(sh[...,None]*R.get('shd',.42)*(np.asarray(land_m)[...,None]>128)).astype('int16');im=Image.fromarray(np.clip(A,0,255).astype('uint8'));d=ImageDraw.Draw(im);del A
    for g,p in R['水面']:poly(g.buffer(0) if not R.get('landu') else g.buffer(0).intersection(R['landu']),WATC)
    O={'park':0,'garden':1,'jgarden':1,'green':1,'lawn':1}
    for g,p in sorted(R['地块'],key=lambda q:O.get(q[1]['kind'],2)):(lambda c:c and poly(g,c))(R.get('pc',{}).get(p['kind'],PC.get(p['kind'],'#d3c7a9')))
    for g,p in R['铁路']:
        if g.geom_type=='LineString':d.line(T(g.coords),fill='#cbbfa6',width=int(4.6*X));d.line(T(g.coords),fill='#6d6862',width=max(1,int(1.5*X)))
    for k in('人行道石板','平石收边','步道红砖','巷子','石砖','柏油（大街）','柏油（公路）'):
        for g,p in R['路面']:
            if p['material']==k:poly(g,R.get('rc',{}).get(k,RC[k]))
    for g,p in R['路面']:
        if p['material'] not in RC:poly(g,'#cdbd9b')
    if over:over(d,T,poly,X,im);d=ImageDraw.Draw(im)
    for g,p in (R['线状物'] if lines else []):
        c={'hedge':'#6f9a4e','moorl':'#8c7a5a','brook':'#74bfca','stonewall':'#a89d86','lowwall':'#b5a98f'}.get(p['kind'],'#a48c68');c=p.get('col') or c;d.line(T(g.coords),fill=c,width=max(1,int(max(p.get('thick',.1),.35 if p['kind']=='hedge' else .15)*X)))
    def house(q,fl):
        a=q['angle'];w,dd=q['w'],q['d'];ca,sa=math.cos(a),math.sin(a);Q=lambda u,v:((q['x']+u*ca-v*sa-x0)*X,(q['y']+u*sa+v*ca-y0)*X)
        c=np.array([int(q['color'][i:i+2],16) for i in(1,3,5)]);sf=lambda k:tuple(int(max(0,min(255,v))) for v in c*k)
        rf=q.get('roof')
        if rf=='flat':d.polygon([Q(-w/2,-dd/2),Q(w/2,-dd/2),Q(w/2,dd/2),Q(-w/2,dd/2)],fill=sf(1),outline=sf(.75));return
        if rf=='cone':r=w/2*X;cx,cy=Q(0,0);d.ellipse((cx-r,cy-r,cx+r,cy+r),fill=sf(1),outline=sf(.75));return
        if w>=dd:E=[(-w/2,0),(w/2,0)];L1=[(-w/2,-dd/2),(w/2,-dd/2)];L2=[(-w/2,dd/2),(w/2,dd/2)];n=(sa,-ca)
        else:E=[(0,-dd/2),(0,dd/2)];L1=[(-w/2,-dd/2),(-w/2,dd/2)];L2=[(w/2,-dd/2),(w/2,dd/2)];n=(-ca,-sa)
        if rf=='hip':k=min(w,dd)/2;E=[(E[0][0]+(k if w>=dd else 0),E[0][1]+(0 if w>=dd else k)),(E[1][0]-(k if w>=dd else 0),E[1][1]-(0 if w>=dd else k))]
        l=(-n[0]-n[1])*.7
        d.polygon([Q(-w/2,-dd/2),Q(w/2,-dd/2),Q(w/2,dd/2),Q(-w/2,dd/2)],fill=sf(.9))
        d.polygon([Q(*p) for p in(L1[0],L1[1],E[1],E[0])],fill=sf(1.0+.14*l));d.polygon([Q(*p) for p in(L2[0],L2[1],E[1],E[0])],fill=sf(1.0-.14*l));d.line([Q(*E[0]),Q(*E[1])],fill=sf(1.2),width=max(1,int(.22*X)))
    HH=[] if not houses else [(p,q) for _,p in R['房子'] if p['id'] not in skip for q in p.get('parts',[])]+[(e,q) for e in extra for q in e['parts']]
    o=.9*X
    for p,q in HH:
        if p['kind']=='footbridge':continue
        s=min(3,1+.5*(p.get('floors') or 1))*o*.7;c=box(-q['w']/2,-q['d']/2,q['w']/2,q['d']/2);g=affinity.translate(affinity.rotate(c,q['angle'],origin=(0,0),use_radians=True),q['x'],q['y']);d.polygon([(u+s,v+s) for u,v in T(g.exterior.coords)],fill='#7f8a5f' if 0 else '#8b8a72')
    for p,q in HH:house(q,p.get('floors') or 1)
    rs=random.Random(1)
    for g,p in (R['小物件'] if objs else []):
        k=p['kind'];x,y=T([(g.x,g.y)])[0]
        if k in TREE or 'tree' in k or k.endswith('_t'):
            r=TREE.get(k,1.8)*X*(p.get('scale') or 1)**.5*.85;c=rs.choice(['#6f9c48','#7dab52','#648f42']) if k!='palm' else '#5f9a58'
            d.ellipse((x-r+r*.35,y-r+r*.35,x+r+r*.35,y+r+r*.35),fill='#7e8f5a');d.ellipse((x-r,y-r,x+r,y+r),fill=c);r2=r*.55;d.ellipse((x-r2-r*.2,y-r2-r*.2,x+r2-r*.2,y+r2-r*.2),fill={'#6f9c48':'#86b35b','#7dab52':'#93c066','#648f42':'#7aa554','#5f9a58':'#79b26d'}[c])
        elif X>=2 and k in('flowerbed','table','crate','barrel','bench','lamp','cloth','stone','bike'):
            r=.45*X;d.ellipse((x-r,y-r,x+r,y+r),fill={'flowerbed':'#e08a7a','table':'#f1e6cc','crate':'#b98d58','barrel':'#a5764a','bench':'#a5764a','lamp':'#4d5357','cloth':'#f4f0e4','stone':'#b7b0a2','bike':'#5a6468'}[k])
    return im,T
def tags(im,T,items,s=1.,col='#c4452f'):
    d=ImageDraw.Draw(im);f=ImageFont.truetype(FP,int(30*s))
    for n,x,y in items:
        u,v=T([(x,y)])[0];r=24*s;d.ellipse((u-r,v-r,u+r,v+r),fill=col,outline='#fff',width=int(4*s));d.text((u,v),str(n),font=f,fill='#fff',anchor='mm')
if __name__=='__main__':
    import sys
    R=load(sys.argv[1]);b=R['box'];im,T=draw(R,float(sys.argv[2]));d=ImageDraw.Draw(im);f=ImageFont.truetype(FP,24)
    for g,p in R['道路']:
        if p.get('name') and len(sys.argv)>3:q=g.interpolate(.5,True);u,v=T([(q.x,q.y)])[0];d.text((u,v),p['name'],font=f,fill='#7a1f10',anchor='mm',stroke_width=3,stroke_fill='#fff')
    for g,p in R['地标和店铺']:
        if p.get('name') and len(sys.argv)>3:u,v=T([(g.x,g.y)])[0];d.text((u,v),p['name'],font=ImageFont.truetype(FP,17),fill='#163c55',anchor='mm',stroke_width=2,stroke_fill='#fff')
    im.save(f'/tmp/t/now_{sys.argv[1]}.png');print(im.size)

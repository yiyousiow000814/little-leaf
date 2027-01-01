# 现在和改后的平面并排。python3 plan.py 地方 每米几点
import sys,importlib,math,json
sys.argv=[sys.argv[0]]+sys.argv[1:];REG=sys.argv[1];px=float(sys.argv[2])
import rp,streets
from streets import nm
from PIL import Image,ImageDraw,ImageFont
from shapely.geometry import Point,box
from shapely import affinity
from shapely.ops import unary_union
C=importlib.import_module('c_'+REG);R=rp.load(REG);OX,OY=C.P['org'];SL,W=streets.streets(R,OX,OY,getattr(C,'ALIAS',{}),getattr(C,'CUT',{}));R['pc']=C.P.get('pc',{});R['rc']=C.P.get('rc',{});R['shd']=C.P.get('shd',.42);F=lambda s:ImageFont.truetype(rp.FP,int(s))
b=getattr(C,'BOX',None) or R['box'];land=C.P.get('land','#a9bf74')
A,T=rp.draw(R,px,b,land)
R2=R
if hasattr(C,'draw0'):C.draw0(ImageDraw.Draw(A),lambda P:T([(x+OX,y+OY) for x,y in P]),px)
B,T=rp.draw(R2,px,b,land,streets.paver(C.P,SL,W));d=ImageDraw.Draw(B);l=lambda P:T([(x+OX,y+OY) for x,y in P])
# 街上新加的东西，用小点画出来
for n,step,col,off,mode in C.DOTS:
    L=SL[n];t=step/2;i=0
    while t<L.length:
        x,y,tx,ty=nm(L,t);w=W[n]/2+off
        if mode=='cross':
            p=l([(x-ty*w,y+tx*w),(x+ty*w,y-tx*w)]);d.line(p,fill='#6b5b45',width=max(1,int(.3*px)));
            for k in range(1,6):u,v=l([(x-ty*w*(1-k/3),y+tx*w*(1-k/3))])[0];r=.55*px;c=col[k%len(col)];d.ellipse((u-r,v-r,u+r,v+r),fill=c)
        elif mode=='sail':
            x2,y2,_,_=nm(L,t+step*.62);d.polygon(l([(x-ty*w,y+tx*w),(x+ty*w,y-tx*w),(x2+ty*w,y2-tx*w),(x2-ty*w,y2+tx*w)]),fill=col[i%len(col)],outline='#8a775c')
        else:
            e=1 if i%2 else -1;u,v=l([(x-ty*w*e,y+tx*w*e)])[0];r={'big':1.25,'tree':3.1}.get(mode,.85)*px;d.ellipse((u-r,v-r,u+r,v+r),fill=col[i%len(col)],outline='#fff' if mode!='tree' else '#2f5230',width=max(1,int(.25*px)))
        t+=step;i+=1
import os
if os.path.exists(f'/tmp/t/新平面_{REG}.json'):
    for q in json.load(open(f'/tmp/t/新平面_{REG}.json'))['街上的造型']:
        if '边' in q:d.polygon(T(q['边']),fill=q.get('颜色') or ('#e8a13a' if q['种类']=='挂' else '#c8503f'),outline='#fff')
hid={p.get('id'):p for _,p in R['房子']}
def ring(g,c='#d23c22',w=1.1):
    for q in getattr(g,'geoms',[g]):d.line(T(q.exterior.coords),fill='#fff',width=int((w+.9)*px));d.line(T(q.exterior.coords),fill=c,width=int(w*px))
geo={p.get('id'):g for g,p in R['房子']}
for n,what,kind,loc in C.CHG:
    if kind=='b':g=geo[loc];ring(g.buffer(2.2).simplify(.3))
    elif kind=='bb':[ring(geo[i].buffer(1.8).simplify(.3)) for i in loc]
    elif kind=='s':
        pass
# 设施，全部
if hasattr(C,'draw2'):C.draw2(d,l,px)
sk=set(getattr(C,'FACSKIP',()));fac=[];ff=F(5.6*px if px*5.6>17 else 17)
TY={'parking':'停车场'}
bx=box(*b)
for g,p in R['地标和店铺']:
    if p.get('name') and bx.contains(g) and p.get('place') in(REG,None,getattr(C,'PLACE',REG)):fac.append((p['name'],g.x,g.y))
for g,p in R['房子']:
    u=p.get('use') or ''
    if u.startswith('厕所'):fac.append(('公厕',g.centroid.x,g.centroid.y))
for g,p in R['地块']:
    if p.get('kind')=='parking' and g.area>12:fac.append(('P',g.centroid.x,g.centroid.y))
used=[]
def lab(D,s,x,y,c,f,force=True):
    u,v=T([(x,y)])[0];w=D.textlength(s,font=f);h=f.size
    for dy in(0,-1.15,1.15,-2.3,2.3,-3.4,3.4,-4.6,4.6,-5.8,5.8):
        for dx in(0,-.55,.55,-1.1,1.1):
            r=(u-w/2+dx*w-3,v-h/2+dy*h-1,u+w/2+dx*w+3,v+h/2+dy*h+1)
            if r[0]<4 or r[1]<4 or r[2]>D.im.size[0]-4 or r[3]>D.im.size[1]-4:continue
            if not any(r[0]<q[2] and r[2]>q[0] and r[1]<q[3] and r[3]>q[1] for q in used):
                used.append(r);D.rounded_rectangle(r,4,fill=c);D.text(((r[0]+r[2])/2,(r[1]+r[3])/2),s,font=f,fill='#fff',anchor='mm');return True
    return False
# 改动的号码先占位置
it=[]
for i,(n,what,kind,loc) in enumerate(C.CHG,1):
    if kind=='s':q=SL[loc[0]].interpolate(loc[1],normalized=True);x,y=q.x+OX,q.y+OY
    elif kind=='b':c=geo[loc].centroid;x,y=c.x,c.y
    elif kind=='bb':c=geo[loc[0]].centroid;x,y=c.x,c.y
    else:x,y=loc[0]+OX,loc[1]+OY
    it.append((i,x,y));u,v=T([(x,y)])[0];r=8*px*.8;used.append((u-r,v-r,u+r,v+r))
miss=[]
for D in(ImageDraw.Draw(A),d):
    k=len(used)
    if D is not d:sv=list(used)
    for s,x,y in fac:
        if D is d and s in getattr(C,'NEWPOS',{}):x,y=C.NEWPOS[s]
        s2=s.replace(C.P.get('cut','~~'),'') if s!=REG else s
        if s=='P':
            u,v=T([(x,y)])[0];r=4.2*px;D.rounded_rectangle((u-r,v-r,u+r,v+r),4,fill='#2f6db0');D.text((u,v),'P',font=F(6*px),fill='#fff',anchor='mm')
        elif not lab(D,s2,x,y,'#2a5674',ff) and D is d:miss.append(s)
    if D is not d:used[:]=sv
rp.tags(B,T,it,px*.42)
# 拼版
W_,H_=A.size;gap=30;top=110;K=C.CHG;cols=3;fs=max(26,W_*2/112);rows=math.ceil(len(K)/cols);rowh=fs*2.75;bot=int(rows*rowh+fs*3.4);S=Image.new('RGB',(W_*2+gap*3,top+H_+bot),'#fbf7ec');S.paste(A,(gap,top));S.paste(B,(gap*2+W_,top));D=ImageDraw.Draw(S)
D.text((gap+W_/2,top/2),f'{C.TITLE} 现在',font=F(62),fill='#23404f',anchor='mm');D.text((gap*2+W_*1.5,top/2),f'{C.TITLE} 改后',font=F(62),fill='#23404f',anchor='mm')
cw=(S.width-gap*2)/cols;y0=top+H_+fs*.9
for i,(n,what,*_) in enumerate(K):
    x=gap+(i%cols)*cw;y=y0+(i//cols)*rowh;r=fs*.62;D.ellipse((x,y,x+2*r,y+2*r),fill='#c4452f');D.text((x+r,y+r),str(i+1),font=F(fs*.72),fill='#fff',anchor='mm');D.text((x+2*r+14,y-2),n,font=F(fs),fill='#23404f');D.text((x+2*r+14,y+fs*1.2),what,font=F(fs*.76),fill='#5b5a52')
    if D.textlength(what,font=F(fs*.76))>cw-2*r-20:print('太长',n)
D.text((gap,S.height-fs*1.5),f'路、房子的位置都没有动。蓝色牌子是现有的设施，{len(fac)} 处全部还在。红色号码是改的地方。'+getattr(C,'NOTE',''),font=F(fs*.85),fill='#2a5674')
S.save(f'/tmp/t/plan_{REG}.jpg',quality=88);print(S.size,'设施',len(fac),'没地方写',miss);json.dump(fac,open(f'/tmp/t/fac_{REG}.json','w'),ensure_ascii=False)

# 从成品的顶点色量出色号表：python3 autocol.py id。cols_id.py 给 PAL（材料名,主要色,粗糙度,说明）、NAME、EXTRA
import sys,glob,csv,io,os,importlib,re,numpy as np
sys.path.insert(0,'/tmp/t/gds');from colors import rd,hx,H
I=sys.argv[1];C=importlib.import_module('cols_'+I);L=lambda c:c@np.array([.299,.587,.114])
W=[(n,H(h),r,g,set(m.split())) for n,h,r,g,m in C.PAL];D={};miss=[]
skip=lambda f:'远看' in f
for f in sorted(glob.glob(f'src_{I}/站_*.glb')+glob.glob(f'src_{I}/件_碎石*.glb')+glob.glob(f'src_{I}/lift/*.glb')):
    if skip(f):continue
    b=os.path.basename(f)[:-4].replace('站_','');b='电梯轿厢' if '轿厢' in b else '电梯门' if re.match(r'\d_\d',b) else '电梯缆绳' if '缆绳' in b else b
    for mt,c in rd(f):
        ok=[i for i,w in enumerate(W) if mt in w[4]]
        if not ok:miss.append((b,mt,len(c)));continue
        d=np.stack([np.linalg.norm(c-W[i][1],axis=1) for i in ok],1);j=d.argmin(1)
        far=d.min(1)>.17
        if far.mean()>.03:q=c[far];miss.append((b,mt,'%d%%'%(far.mean()*100),hx(np.median(q,0))))
        for k in np.unique(j):
            g=(j==k)&~far
            if g.sum()>max(8,.004*len(c)):D.setdefault(ok[k],{}).setdefault(b,[]).append(c[g])
O=[]
for i,(n,h,r,g,m) in enumerate(W):
    if i not in D:print('没用到',n);continue
    c=np.concatenate([x for v in D[i].values() for x in v]);l=L(c);o=np.argsort(l);q=lambda p:c[o[min(len(o)-1,int(p*len(o)))]]
    p=sorted(D[i],key=lambda b:-sum(len(x) for x in D[i][b]));O.append(['、'.join(p[:6])+('等' if len(p)>6 else ''),n,hx(q(.96)),hx(np.median(c[abs(l-np.median(l))<.05],0)),hx(q(.04)),r,g])
O+=C.EXTRA
w=io.StringIO();csv.writer(w).writerows([['部位','材料','最浅','主要','最深','粗糙度','会不会发光']]+O);open(f'色号_{I}.csv','w',encoding='utf-8-sig').write(w.getvalue());print('漏',miss)
from PIL import Image,ImageDraw,ImageFont
F=lambda s:ImageFont.truetype('/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc',s);rh=62;n=(len(O)+1)//2;im=Image.new('RGB',(2400,130+n*rh),'#f6f2e8');d=ImageDraw.Draw(im);d.text((40,30),C.NAME+'  色号图（最浅 / 主要 / 最深，材料自己的颜色，没有加光）',font=F(38),fill='#3a3230')
for i,r in enumerate(O):
    x=40+i//n*1190;y=100+i%n*rh;d.text((x,y+4),r[1],font=F(22),fill='#2c2624');t=r[0];t=t if len(t)<30 else t[:29]+'…';d.text((x,y+32),t,font=F(15),fill='#7a6e66')
    for j,c in enumerate(r[2:5]):
        if str(c).startswith('#'):X=x+500+j*210;d.rounded_rectangle((X,y+6,X+90,y+rh-10),6,fill=c);d.text((X+98,y+18),c,font=F(20),fill='#5a504a')
os.makedirs('图纸_'+I,exist_ok=True);im.save(f'图纸_{I}/{getattr(C,"SHEET","14_色号图.png")}')

"""Visible, additive furniture details. Never rotate, replace or hide a designed item."""
from functools import lru_cache
from math import cos, sin, pi, tau
from random import Random
import zlib

import numpy as np
from mesh import Frame, shade
from trace_models import CLOTH, INK, GOLD, ring, vessel, paper

PREFIX = 'M/seat_'
CREAM, OAK, SEAM = 'f3dfb0', 'ad7749', '704328'


def pad(f,c,depth=.035,side=0,r=.164):
    """Warp a sewn rim around a depression, with a closed skirt to the actual seat."""
    def p(j,k):
        t=j*tau/20
        x,y=cos(t),sin(t)
        h=.009+depth*k**2*(1-.28*side*x)
        return (r*k*x,r*k*y*.84,h)
    for j in range(20):
        a,b=p(j,1),p(j+1,1)
        f.q((*a[:2],0),(*b[:2],0),b,a,shade(c,.78))
        for k in (.34,.67,1.):
            u,v=p(j,k),p(j+1,k)
            if k==.34:
                f.tri((0,0,.009),u,v,shade(c,.84))
            else:
                f.q(p(j,k-.33),u,v,p(j+1,k-.33),shade(c,.82+.17*k))
        f.rod(a,b,.004,shade(c,.74),n=4)
    f.ball(0,0,.01,.012,shade(c,.63),1,.34)


def dial(f,x,r,minute=5):
    f.rod((x,-r*.31,r*1.2),(x,r*.31,r*1.2),r,'b34d35',n=14)
    f.rod((x,-r*.33,r*1.2),(x,-r*.38,r*1.2),r*.9,CREAM,n=14)
    for i in range(12):
        t=i*pi/6
        f.b(x+.73*r*sin(t),-.392*r,r*(1.2+.73*cos(t)),.003,.002,.005,INK)
    for angle,length in ((minute*pi/30,.65),(pi*.56,.42)):
        f.rod((x,-.43*r,r*1.2),(x+length*r*sin(angle),-.43*r,r*(1.2+length*cos(angle))),.002,INK,n=4)
    for side in [-1,1]:
        f.rod((x+side*.4*r,0,r*.57),(x+side*.66*r,0,.002),.005,GOLD)
        f.ball(x+side*.59*r,0,r*2.17,r*.43,GOLD,1,.6)


def draw(key):
    if not key.startswith(PREFIX):
        raise KeyError(key)
    k=key[len(PREFIX):]
    f=Frame(key=key)
    rnd=Random(521)
    if k.startswith('shade_'):
        _,style,width,height=k.split('_')
        width,height=int(width)/100,int(height)/100
        n=max(8,round(width/.066))
        for j in range(n):
            folded=(j%2)*.016
            x=((j+.5)/n-.5)*width
            f.b(x,.076+folded,height/2,width/n+.001,.023,height,shade('605264',.83+.14*(j%2)))
            f.b(x,.076+folded,.062,width/n+.001,.026,.022,'92705d')
            if style=='layer':
                f.b(x,.119+folded,height/2-.034,width/n+.001,.018,height-.042,shade('94654f',.86+.13*(j%2)))
        if style=='layer':f.b(0,.107,height/2-.009,width+.035,.006,height+.035,'cdb393')
        for i in range(7):f.ball((i-3)*width*.15,.058,height-.03,.009,GOLD)
    elif k in ('fur','dense','halo','white','wool'):
        for i in range({'fur':15,'dense':35,'white':29,'halo':43,'wool':13}[k]):
            t=rnd.random()*tau
            r=rnd.uniform(.085,.108) if k=='halo' else rnd.uniform(.008,.095)
            x,y=r*cos(t),r*sin(t)
            a=t+1.57+rnd.uniform(-.7,.7)
            c=('f6e5ba','e4bb94','754536','d8905d')[i%4] if k not in ('white','wool') else 'fff2d7'
            g=f.sub(x,y,.002,a)
            g.rod((-.011,-.002,0),(0,0,.001),.0017,c,n=3)
            g.rod((0,0,.001),(.012,-.003,0),.0014,c,.0005,n=3)
    elif k in ('claw','thread','polish','gouge','slivers','peel'):
        for i in range({'claw':7,'thread':1,'polish':6,'gouge':11,'slivers':8,'peel':7}[k]):
            x=(i%4-1.5)*.006
            y=rnd.uniform(-.026,.026)
            length=rnd.uniform(.026,.053)
            c='d9b079' if k=='polish' else '38658b' if k=='peel' else 'd6a45d'
            if k=='thread':
                f.b(0,0,.001,.047,.009,.002,'643920')
                f.b(0,-.005,.002,.047,.002,.002,c)
            elif k in ('polish','peel'):
                f.ball(x,y,.001,.005,c,length/.005,.28)
            else:
                g=f.sub(x,y,0,rnd.uniform(-.14,.14))
                g.rod((0,-length,.002),(.004,length,.002),.0027,'663e2c',.001,n=4)
                g.rod((.003,-length,.002),(.007,length,.002),.0015,c,.0005,n=4)
                if k in ('claw','slivers'):
                    g.rod((0,0,.002),(.004,.017,.009),.0029,c,.0008,n=4)
    elif k.startswith('cloth') or k in ('hollow','dip','left','sack','patch','old','pair','saddle','fresh','fade','plump','woven','blue','red'):
        c=CLOTH[int(k[-1])%8] if k.startswith('cloth') else dict(
            sack='cdb181',old='af8757',fresh='568c7c',patch='a7a584',hollow='9b7250',
            left='957c59',red='ab7055',blue='758e96',dip='ab824c',saddle='8f4c2f').get(k,'ae805e')
        if k=='pair':pad(f,'476374',.028)
        g=f.sub(0,0,.033 if k=='pair' else 0)
        pad(g,c, .049 if k in ('hollow','left','plump','saddle') else .018 if k=='dip' else .013,
            1 if k=='left' else 0,.14 if k=='dip' else .164)
        if k in ('patch','old','sack','woven','fade','red','blue'):
            for j in range(11):
                g.b(0,(j-5)*.014,.016,.236,.003,.002,shade(c,1.1))
            for j in (-1,1):
                g.b(j*.089,0,.021,.011,.185,.003,shade(c,.63))
            if k in ('patch','old'):
                for j in range(4 if k=='patch' else 1):
                    a=g.sub((j%2-.5)*.107,(j//2-.5)*.09,.022,j*.2)
                    a.b(0,0,0,.077,.063,.003,CLOTH[j+1])
                    for n in range(5):
                        for side in [-1,1]:a.b(.014*(n-2),side*.03,.002,.003,.011,.002,CREAM)
            if k in ('red','blue'):
                for i in range(7):
                    g.rod((-.05+i*.012,.014,.021),(-.044+i*.012,.056,.023),.002,'b04030' if k=='red' else '315692',n=3)
    elif k=='piano':
        for sign in [-1,1]:
            g=f.sub(sign*.134,0,0)
            if sign>0:g.b(0,0,.029,.255,.215,.058,OAK)
            pad(g.sub(0,0,.058 if sign>0 else 0),'844b38' if sign>0 else 'ba7546',.015,0,.124)
    elif k in ('alarm','triple','watch'):
        if k=='triple':
            for i in range(3):dial(f,(i-1)*.094,.042,5)
        else:
            dial(f,0,.052,0)
            if k=='watch':
                ring(f,.083,0,.005,.016,GOLD)
                f.b(.083,-.032,.006,.009,.044,.008,GOLD)
                f.b(.09,-.05,.006,.018,.011,.008,GOLD)
    elif k=='fox':
        f.ball(0,0,.049,.092,'c66a37',.72,.68,n=9)
        f.ball(0,-.036,.114,.059,'e48c43',.82,.82,n=9)
        for side in [-1,1]:
            x=.034*side
            f.rod((x,-.034,.14),(x*1.34,-.03,.194),.022,SEAM,.003,n=4)
            f.ball(x*.56,-.078,.119,.012,INK,.27,.22)
            f.ball(x*.54,-.075,.104,.018,CREAM,.58,.55)
        f.ball(0,-.088,.107,.009,INK)
        for j in range(11):
            f.ball(.082*cos(-j*.27),.069*sin(-j*.27),.052,.027,'d87732' if j<8 else CREAM)
    elif k in ('wear','edge','cup','track','feet','heel','footprint','dents'):
        if k=='cup':
            for j in range(14):
                f.rod((.037*cos(.41*j),.037*sin(.41*j),.001),(.037*cos(.41*(j+1)),.037*sin(.41*(j+1)),.001),.0017,'966540',n=3)
        elif k=='track':
            for i in range(18):
                t=i*.31
                f.b(.004*cos(t),-.34+.04*i,.001,.021,.042,.003,'855a3a',rot=.036*sin(t))
                f.b(.015+.004*cos(t),-.34+.04*i,.002,.004,.04,.002,'c29464')
        elif k=='footprint':
            for j in range(5):
                g=f.sub((j-2)*.117,.04*(-1)**j,0)
                g.ball(0,0,.001,.022,'856949',1.32,.06)
                for side in [-1,1]:g.ball(side*.014,-.028,.001,.009,'856949',1.3,.11)
        else:
            for i in range(5 if k=='dents' else 2 if k=='heel' else 1):
                x=.104*(i-(2 if k=='dents' else .5)) if k in ('heel','dents') else 0
                r=.035 if k in ('feet','heel','dents') else .11
                f.ball(x,0,.001,r,'ab7a51',1.17,.0016/r)
                f.ball(x,.004,.002,r*.84,'8e623d',1.15,.0016/r)
    elif k in ('sock','knot','sheep','flower'):
        for j in range(5):
            z=.028+j*.016
            f.rod((0,0,z-.012),(0,0,z+.005),.057,('d09f4a','bb5038','f2cd88')[j%3] if k=='sock' else 'b58d5f',n=8)
        if k=='knot':
            for i in range(3):f.ball(.027*i-.026,-.053,.068,.016,'ddbd7d')
        if k=='sheep':
            for j in range(8):f.ball(.054*cos(j),.054*sin(j),.066+.016*sin(j*3),.019,CREAM)
        if k=='flower':
            for j in range(6):f.ball(.074+.022*cos(j),-.035,.115+.022*sin(j),.014,'e0a34a')
            f.rod((.048,0,.038),(.074,-.035,.115),.005,'738442')
    elif k in ('blanket','shawl','coat','strings','scarves','pouch','unfinished'):
        if k=='pouch':
            f.b(0,-.047,-.117,.19,.086,.18,'8c5032')
            for i in range(5):
                x=.029*(i-2)
                f.rod((x,-.047,-.074),(x,-.05,.016),.005,'726456',n=5)
                f.b(x,-.05,.016,.014,.014,.006,'585342')
            for x in (-.067,.067):f.b(x,0,-.017,.032,.104,.037,SEAM)
        elif k=='strings':
            for i in range(10):
                f.ball((i-4.5)*.034,0,.009,.009,'c7aa77')
            f.b(0,0,.007,.353,.009,.009,'a87f50')
        else:
            qty=3 if k=='scarves' else 1
            w=.083 if qty>1 else .29
            for j in range(qty):
                g=f.sub((j-(qty-1)/2)*.108,0,.009)
                c=CLOTH[(j+int(k=='blanket'))%8]
                g.b(0,0,0,w,.153,.017,c)
                for side in (-1,1):
                    d=.215+.052*(1+side)+j*.023
                    g.b(0,.072*side,-d*.5,w,.018,d,c)
                    for dz in (.028,.044):
                        g.b(0,.083*side,-d+dz,w,.004,.008,CREAM)
                    for i in range(8):
                        g.b((i-3.5)*w/8,.074*side,-d-.012,.006,.008,.032+rnd.random()*.02,CREAM)
    elif k=='bottle':
        f.rod((0,0,0),(0,0,.153),.056,'76a1a2',.051,n=10)
        f.rod((0,0,.15),(0,0,.174),.052,'7fa6a8',.024,n=10)
        f.rod((0,0,.17),(0,0,.194),.024,'b58047',n=10)
        for j in range(17):
            t=j*2.4
            f.ball(.054*cos(t),.054*sin(t),.016+.019*(j//3),.012,CLOTH[j%8],1,.72)
    elif k in ('yarn','pumpkin','warmer','stars','note','wedges','letter','boots','paper','books','bucket','lamp','basin','hammer','radio','jar','feather','ticket','box','quilt','board'):
        small(f,k)
    elif k.startswith('rail'):
        rail(f,k)
    else:
        raise KeyError(key)

def small(f,k):
    if k=='yarn':
        f.ball(0,0,.064,.066,'b2483d',n=10)
        for j in range(6):
            ring(f,0,0,.04+j*.009,.063,'e07b57',wire=.002)
        for j in range(8):
            f.rod((.05+.015*j,.012*sin(j),.003),(.065+.015*j,.012*sin(j+1),.003),.002,'b2483d')
    elif k=='pumpkin':
        for j in range(8):
            f.ball(.044*cos(j*pi/4),.044*sin(j*pi/4),.068,.055,'de8532',1,1.17)
        f.rod((0,0,.086),(.009,.006,.142),.008,'627043')
    elif k in ('ticket','box','letter'):
        f.b(0,0,.051,.258,.165,.102,OAK)
        for j in range(3):
            f.b(0,0,.105+.009*j,.167,.11,.008,CREAM,rot=j*.08)
        for j in (-1,1):f.b(j*.057,0,.12,.01,.124,.037,SEAM)
        f.ball(0,0,.133,.017,'ad463e',1,.23)
    elif k=='boots':
        for j in (-1,1):
            x=j*.069
            f.b(x,0,.013,.106,.213,.026,INK)
            f.ball(x,-.029,.067,.058,'995634',1.56,.84)
            f.rod((x,.048,.045),(x,.048,.233),.062,'9f6341',.058)
            f.rod((x,.048,.233),(x,.048,.239),.05,INK)
            for i in range(3):f.b(x,-.012,.115+i*.033,.063,.008,.013,GOLD)
    elif k in ('bucket','basin','jar','lamp'):
        if k=='bucket':
            f.rod((0,0,0),(0,0,.34),.151,'799694',.132,n=11)
            for h in (.017,.302,.339):ring(f,0,0,h,.153-h*.05,SEAM)
        elif k=='basin':
            vessel(f,0,0,'748d94',.156,True)
            f.rod((0,0,.146),(0,0,.152),.139,'9dbecc')
        elif k=='lamp':
            f.rod((0,0,0),(0,0,.02),.064,GOLD)
            f.rod((0,0,0),(0,0,.165),.014,GOLD)
            f.rod((0,0,.131),(0,0,.225),.081,'ffdb82',.05,n=9)
        else:
            f.rod((0,0,0),(0,0,.131),.055,'cfac76',.049)
            f.rod((0,0,.131),(0,0,.144),.053,'974636')
    elif k=='hammer':
        f.b(0,-.018,.017,.026,.18,.031,OAK)
        f.b(0,.065,.023,.119,.04,.046,INK)
    elif k=='warmer':
        f.ball(0,0,.028,.096,'a44136',1.35,.29,n=10)
        f.b(0,.124,.029,.058,.05,.039,'963e36')
        f.b(0,.151,.029,.039,.013,.03,CREAM)
        for j in range(8):f.b(0,(j-3.5)*.016,.051,.084,.006,.009,'b75e45')
    elif k=='stars':
        for j in range(4):
            g=f.sub((j-1.5)*.085,0,.13+.03*sin(j))
            g.rod((0,0,-.146-.03*sin(j)),(0,0,0),.003,GOLD)
            for i in range(5):
                g.rod((0,0,0),(.033*sin(i*tau/5),0,.033*cos(i*tau/5)),.011,GOLD,.001)
    elif k in ('note','books','paper'):
        paper(f,2 if k=='books' else 1)
    elif k=='radio':
        f.b(0,0,.078,.23,.089,.156,OAK)
        f.b(0,-.046,.103,.201,.01,.064,'503831')
        for j in range(8):f.b((j-3.5)*.022,-.054,.104,.006,.008,.054,'cfb087')
        for j in [-1,1]:f.rod((j*.066,-.035,.04),(j*.066,-.063,.04),.019,GOLD)
        f.rod((.089,0,.143),(.128,0,.31),.003,'c4bfa9')
    elif k=='quilt':
        f.b(0,0,.044,.548,.257,.088,'a75942')
        for i in range(4):
            for j in range(2):
                f.b((i-1.5)*.134,(j-.5)*.126,.093,.131,.122,.013,CLOTH[i+j])
    elif k=='feather':
        f.rod((0,-.088,.004),(0,.085,.003),.002,OAK,n=4)
        for j in range(10):
            for side in (-1,1):
                f.rod((0,.009*j-.04,.005),(side*(.027-.002*j),.009*j-.016,.006),.005,CREAM,.001,n=4)
    elif k=='board':
        f.b(0,0,.031,.317,.203,.062,OAK)
        for i in [-1,1]:f.b(i*.11,0,.063,.018,.192,.004,'874a33')
    else:
        raise KeyError(k)


def rail(f,k):
    if k=='railprints':
        f.ball(0,0,.028,.023,CREAM,1.1,.22)
        for j in range(4):
            f.b((j-1.5)*.011,.024,.03,.007,.031-.003*abs(j-1.5),.007,CREAM)
    elif k=='railgrass':
        for i in range(6):
            f.rod((0,0,.03),(.053*sin(i),.051*cos(i),.079+.029*cos(i)),.006,'819655')
        ring(f,0,0,.029,.032,'c39953')
    else:
        c={'railred':'ba4234','railwhite':'ead7bb','railgreen':'72814a','railshine':'d39859'}[k]
        f.rod((0,0,-.033),(0,0,.056),.034,c,n=10)


@lru_cache(None)
def mesh_data(api,model):
    """Measure the compressed GLB, including the existing cushion or shelf clutter."""
    item=api.catalog[model]
    part=item[7] if len(item)>7 else 0
    with (api.TARGET/(f'meshes{part}.bin' if part else 'meshes.bin')).open('rb') as fp:
        fp.seek(item[0])
        raw=zlib.decompress(fp.read(item[1]))
    offset=0
    groups=[]
    while offset<len(raw):
        _,count,size=map(int,np.frombuffer(raw,dtype='<u4',count=3,offset=offset))
        offset+=12
        xyz=np.frombuffer(raw,dtype='<f4',count=count*3,offset=offset).reshape(-1,3)
        offset+=40*count
        ix=np.frombuffer(raw,dtype='<i4',count=size,offset=offset).reshape(-1,3)
        offset+=4*size
        groups.append(xyz[ix])
    tri=np.concatenate(groups)
    lo,hi=tri.min((0,1)),tri.max((0,1))
    p,a,b=tri[:,0],tri[:,1]-tri[:,0],tri[:,2]-tri[:,0]
    det=a[:,0]*b[:,2]-a[:,2]*b[:,0]
    ok=abs(det)>.000001
    return lo,hi,p[ok],a[ok],b[ok],det[ok]


@lru_cache(None)
def top(api,model,x,y):
    _,_,p,a,b,det=mesh_data(api,model)
    dx=x-p[:,0]
    dy=y-p[:,2]
    u=(dx*b[:,2]-dy*b[:,0])/det
    v=(dy*a[:,0]-dx*a[:,2])/det
    ok=(u>-.0001)&(v>-.0001)&(u+v<1.0001)
    if ok.any():
        return float((p[:,1]+u*a[:,1]+v*b[:,1])[ok].max())


def flat(api,model,x,y,w,d):
    zs=[top(api,model,x+u,y+v) for u,v in ((0,0),(w,0),(-w,0),(0,d),(0,-d),(.65*w,.65*d),(-.65*w,.65*d),(.65*w,-.65*d),(-.65*w,-.65*d))]
    if all(z is not None for z in zs) and max(zs)-min(zs)<.009:
        return x,y,max(zs)+.001


@lru_cache(None)
def sites(api,model,role):
    lo,hi,*_=mesh_data(api,model)
    if role=='arms':
        result=[]
        for side in (-1,1):
            for u in (.91,.88,.84,.96,.8,.76):
                x=float(hi[0] if side>0 else lo[0])*u
                spot=flat(api,model,x,.067,.015,.049)
                if spot and .492<spot[2]<.88:
                    result.append(spot)
                    break
        return result
    if role=='feet':
        # Find disconnected feet, not a full plinth or a box base.
        _,_,p,a,b,_=mesh_data(api,model)
        sole=(p[:,1]<.007)&(abs(a[:,1])<.001)&(abs(b[:,1])<.001)
        pts=np.vstack([p[sole],(p+a)[sole],(p+b)[sole]])[:,[0,2]]
        result=[]
        for i in (-1,1):
            for j in (-1,1):
                q=pts[(pts[:,0]*i>.08)&(pts[:,1]*j>.08)]
                if len(q)<3 or np.ptp(q,axis=0).max()>.123:return []
                x,y=(q.max(0)+q.min(0))/2
                result.append((float(x),float(y),0))
        return result
    if role=='back':
        for y in np.arange(float(lo[2])+.03,0,.017):
            spot=flat(api,model,0,float(y),.12,.021)
            if spot and .64<spot[2]<1.48:return [spot]
        return []
    if role=='piano':
        for y in (.282,.262,.245,.321):
            p=flat(api,model,0,y,.255,.112)
            if p and .32<p[2]<.65:return [p]
        return []
    if role=='bed':
        candidates=[(x,y) for y in (.39,.22,.56,.04) for x in (0,.22,-.22)]
        w,d=.274,.133
    elif role=='pillow':
        candidates=[(x,y) for y in (-.68,-.59,-.72,-.53) for x in (0,.32,-.32,.38)]
        w,d=.139,.11
    elif role in ('alarm','triple','jar','radio','lamp','watch','bottle','hammer'):
        w,d={'triple':(.14,.03),'radio':(.116,.056),'hammer':(.068,.105),'lamp':(.081,.083)}.get(role,(.062,.054))
        candidates=[(x,y) for y in (.12,-.12,.092,-.092,0,.15,-.15) for x in (0,.115,-.115)]
    else:
        candidates=[(x,y) for y in (.122,.087,.16,.056,0,-.05,-.12,.21) for x in (0,.037,-.037)]
        w,d=(.107,.106) if role=='fur' else (.14,.122) if role=='stool' else (.164,.138)
    for x,y in candidates:
        spot=flat(api,model,x,y,w,d)
        if spot and .075<spot[2]<(.64 if role in ('seat','fur','stool') else 1.2):
            return [spot]
    return []


def windows(h,level,fl):
    result=[]
    for w in fl.get('窗',[]):
        if isinstance(w.get('中'),list):
            result.append(tuple(w['中']))
        elif '在' in w:
            result.append((w['中'],w['在']) if w.get('面') in ('S','N') else (w['在'],w['中']))
    if not result:
        for w in h.get('外观',{}).get('窗',[]):
            if not isinstance(w,dict) or w.get('层',1)!=level+1 or w.get('块') or not isinstance(w.get('中'),(float,int)):continue
            if w.get('面') in ('S','N'):
                result.append((w['中'],h.get('深',0) if w['面']=='N' else 0))
            else:
                result.append((h.get('宽',0)*(.5 if w.get('面')=='E' else -.5),w['中']))
    return result


def items(h,api):
    levels=h.get('外观',{}).get('层',[])
    bottoms={r.get('层',i):r['底'] for i,r in enumerate(levels,1) if isinstance(r,dict) and '底' in r}
    for i,fl in enumerate(h['里面']):
        z=fl.get('地板高',fl.get('底',bottoms.get(fl.get('层',i+1))))
        if z is None and i:continue
        win=windows(h,i,fl)
        for room in fl.get('房间',[]):
            for q in room.get('家具',[]):
                if not isinstance(q,dict) or '放大' in q or q.get('型号') not in api.catalog:continue
                if not any(x in q for x in ('范围','中','弧','心')):continue
                model,u,b,y,a,*_=api.placement(q,(z or 0)+room.get('抬高',0)+q.get('离地',0),3.)
                near=min(((x-u)**2+(v+y)**2 for x,v in win),default=1e4)
                yield (q,model,u,b,y,a,near,room,fl)


def add(out,kind,row,spot):
    _,_,u,b,y,a,*_=row
    x,v,z=spot
    out.append([PREFIX+kind,round(u+x*cos(a)+v*sin(a),5),round(b+z,5),round(y-x*sin(a)+v*cos(a),5),round(a,6)])


def floor_item(out,kind,row,api):
    room=row[7]
    if '范围' not in room:return
    lo,hi,*_=mesh_data(api,row[1])
    r=.19 if kind in ('board','bucket','basin','boots','box','ticket','footprint') else .12
    l,b,u,v=room['范围']
    for x,y in ((hi[0]+r+.035,lo[2]*.64),(lo[0]-r-.035,lo[2]*.64),(0,hi[2]+r+.055),
                (hi[0]+r+.026,0),(lo[0]-r-.026,0)):
        a=row[5]
        xx=row[2]+x*cos(a)+y*sin(a)
        yy=-row[4]+x*sin(a)-y*cos(a)
        if not (l+r<xx<u-r and b+r<yy<v-r):continue
        if any('范围' in q and q['范围'][0]-r<xx<q['范围'][2]+r and q['范围'][1]-r<yy<q['范围'][3]+r
               for q in room.get('家具',[])):continue
        if any(abs(xx-(q['在'] if q.get('向')=='v' else q['中']))<.96 and
               abs(yy-(q['中'] if q.get('向')=='v' else q['在']))<.96 for q in row[8].get('内门',[]) if isinstance(q.get('中'),(int,float)) and '在' in q):continue
        rug=room.get('地毯')
        z=.003
        if isinstance(rug,dict) and '范围' in rug:
            p,m,t,n=rug['范围']
            if p<xx<t and m<yy<n:z=.022
        add(out,kind,row,(x,y,z))
        return


# Only the visible part of a note is matched. A mention of a filling inside
# a pillow, a memory, a sound or a prescribed direction is not a visible prop.
RULES="""
chair fur 每张椅子上都有毛 每张椅子都有猫毛
chair halo 猫坐过的椅子上
sofa white 沙发的毛是白的
arm claw 椅子两边扶手都给猫抓 椅子扶手被猫抓 椅子扶手被抓
arm thread 椅子扶手上一道被线
arm polish 扶手磨亮了 椅子的扶手磨出了 椅子的扶手磨得 扶手给人摸 最旧的那把椅子 长椅的木头，扶手 炉边一张椅子的扶手
shade blind 床头的窗钉了厚布
shade layer 床边两层窗帘
seat hollow 靠窗的坐垫中间塌 靠窗的椅子坐垫塌 坐久了坐垫也凹 靠窗的位子坐垫 中间磨得最低 窗边的坐垫有一个很深 椅子的垫子是自己缝
seat left 坐垫中间凹下去，左边
seat sack 麻袋洗干净，做成了椅垫
seat old 椅垫都是退下来的帆布 椅垫缝了又缝
seat patch 最小那张椅子缝补
seat cloth0 家里每张椅子的布 两把一样的椅子，两个 两张椅子一样旧
seat plump 客人那张比较软
seat fade 椅子的坐垫朝光
seat woven 椅垫、窗帘、灯罩
seat saddle 椅子坐起来像马
seat pair 家里只有一张椅子，坐垫 椅子只有一张，坐垫
seat warmer 热水袋放在椅子
seat feather 坐垫下面压着一根羽毛
seat fresh 最靠门的那块坐垫最新
stool dip 试穿的矮凳中间凹 凳面凹下去一块
stool feet 凳脚磨出四个小坑
bench gouge 长椅上刻着一道
bench polish 长凳靠炉子的 长凳朝火 长椅的一头磨
bench peel 候诊的长椅有一张漆
bench dents 换靴凳前面的地板
chair heel 椅子前面的地板
chair wear 椅子旁边的地板
chair footprint 绕过每一张椅子
legs sock 椅脚穿着毛线袜子
legs knot 椅子腿上缠着各种绳结
legs sheep 椅子腿上缠着毛
legs flower 椅子腿上也长了一朵
chair yarn 椅子下面永远滚着
rock track 摇椅下面的木板
back pouch 腰带上的钉子袋挂在椅背
back blanket 毛毯搭在椅背
back coat 椅子上永远搭着一件毛衣
back shawl 扶手椅上搭着一块
back scarves 椅背上搭着三条围巾
back unfinished 椅背上搭着一条没有织完
back strings 椅背搭着一条量长短的绳子
piano piano 琴凳有两个高度
piano books 琴凳垫高了两本旧书
stand triple 床头三只闹钟
stand alarm 床头的闹钟
stand watch 秒表挂在床头 怀表挂在床头
stand bottle 床头一只玻璃瓶
stand radio 床边的收音机
stand lamp 床头都有一个会亮
stand hammer 床头也放着一把小锤子
stand jar 枕头边放着一小罐酵母
bed stars 铜边剪成小星星
bed note 枕头底下塞着一张小纸条
bed quilt 一床旧被子的花样 每床被子叠得
bed hollow 每只枕头都拍过三下
bed feet 床脚的旧印子
near boots 滑雪靴放在床头 床边放着一双磨平
near basin 自己家床边放着一只接水的盆
near box 皮箱还放在床边
side board 椅子旁边一块木板
side ticket 坐垫旁边的木箱
stairs fox 楼梯扶手的头刻成一只睡着的狐狸
stairs railprints 楼梯扶手上有一排面粉手印
stairs railgrass 楼梯扶手上也绑满
stairs railshine 扶手被滑得特别光 楼梯扶手被手磨 扶手从五楼一路 楼梯扶手被三代
stairs railred 楼梯扶手也是桥上那种红
stairs railgreen 楼梯扶手被桑叶汁
stairs railwhite 楼梯的扶手永远有一层
stairs blanket 一条毯子搭在栏杆上
rug cup 茶杯底在毯子边
"""
MATCH=tuple((token,site,kind) for line in RULES.strip().splitlines()
            for site,kind,*tokens in [line.split()] for token in tokens)


def staircase(h,kind):
    st=h.get('楼梯') or {}
    if kind=='blanket' and st.get('种')=='弯楼梯':
        q=h['里面'][0].get('上楼')
        if not q:return []
        j=q['级数']//2
        angle=(q['起']+(q['止']-q['起'])*(j+.5)/q['级数'])*pi/180
        radius=q['内']+.035
        x=q['心'][0]+radius*cos(angle)
        y=q['心'][1]+radius*sin(angle)
        return [[PREFIX+kind,x,.923+(j+1)*q['每级高'],-y,angle+pi/2]]
    if st.get('种')!='回转' or not st.get('每层'):return []
    a,b,c,d=st['范围']
    x=(a+c)/2+(.05 if a<0 else -.05)
    n=st['每层'][0]['级数']
    rise=st['每层'][0]['升']/n
    count=(n+1)//2-1
    if count<1:return []
    run=(d-b-1)/count
    if kind=='blanket':
        near=c-(c-a-.06)*.5 if a<0 else a
        return [[PREFIX+kind,near+(c-a-.06)*.25,sum(l['升'] for l in st['每层'])+.984,-b-.03,0]]
    if kind=='fox':return [[PREFIX+kind,x,.9+rise,-b-.5*run,0]]
    return [[PREFIX+kind,x,round(.9+(i+1)*rise,5),round(-b-(i+.5)*run,5),0] for i in range(min(6,count))]


def matches(s,role):
    if role in ('arm','chair','back','legs','side'):
        return '椅' in s and not any(t in s for t in ('长椅','桌椅','和','吊椅','半成','一对'))
    if role=='piano':return '钢琴' in s or '琴凳' in s
    if role=='stool':return '凳' in s and '和' not in s
    if role=='bench':return '长凳' in s or '长椅' in s
    if role=='sofa':return '沙发' in s
    if role=='rock':return '摇椅' in s and '一对' not in s and '和' not in s
    if role=='stand':return any(p in s for p in ('床头桌','床头墩','床边小台','床头柜','床边小桌'))
    if role in ('bed','near'):
        return '床' in s and not any(t in s for t in ('桌','柜','灯','头墩','台','车床','吊床','墙','架'))
    if role=='seat':return any(t in s for t in ('椅','坐垫','坐榻','长凳','沙发')) and not any(t in s for t in ('桌椅','和','一对'))
    return False


def point_detail(out,role,kind,row,api):
    q,model,u,z,v,a,*_=row
    lo,hi,*_=mesh_data(api,model)
    if role=='rock':
        for sign in (-1,1):
            add(out,kind,row,(sign*(min(abs(lo[0]),hi[0])-.038),0,.004))
    elif role in ('side','near'):
        floor_item(out,kind,row,api)
    elif kind in ('wear','heel','footprint','dents'):
        add(out,kind,row,(0,hi[2]+.16,.004))
    elif role=='legs' or kind=='feet':
        pts=sites(api,model,'feet')
        for x,y,z0 in pts:
            add(out,kind,row,(x+(.068 if role=='bed' else 0),y,.004))
            if kind=='flower':break
    elif kind=='yarn':
        if sites(api,model,'feet'):
            add(out,kind,row,(0,.03,.005))
    else:
        site={'arm':'arms','back':'back','stand':kind,'piano':'piano','stool':'stool',
              'chair':'fur','sofa':'fur','bed':'bed','bench':'stool'}.get(role,'seat')
        if role=='bed' and kind=='hollow':site='pillow'
        if role=='bed' and kind=='stars':site='back'
        pts=sites(api,model,site)
        if role=='arm' and kind!='claw':pts=pts[:1]
        for pt in pts:
            add(out,kind,row,pt)


def drape(h,furniture,kind):
    choices=[]
    for q,model,u,b,y,a,_,room,fl in furniture:
        if not matches(q['东西'],'bed') or '范围' not in room:continue
        l,v,r,t=room['范围']
        for w in h.get('外观',{}).get('窗',[]):
            if w.get('层')!=fl.get('层') or w.get('块'):continue
            side=w.get('面')
            if side not in ('S','N','E','W'):continue
            m=w['中']
            if side in ('S','N') and not l<m<r:continue
            if side in ('E','W') and not v<m<t:continue
            x,z,angle={'S':(m,v,0),'N':(m,t,pi),'W':(l,m,-pi/2),'E':(r,m,pi/2)}[side]
            plane={'S':0,'N':h['深'],'W':-h['宽']/2,'E':h['宽']/2}[side]
            if abs((z if side in ('S','N') else x)-plane)>.7:continue
            dist=(u-x)**2+(z+y)**2
            if dist>11:continue
            key=PREFIX+'shade_'+kind+'_'+str(round(100*w['宽']))+'_'+str(round(100*w['高']))
            choices.append((dist,[key,x,b+w['底'],-z,angle]))
    return [min(choices)[1]] if choices else []


def supplement(h,used,rows,notes,counters,api):
    furniture=None
    for line in notes:
        if line[3]!='待处理':continue
        text=line[2]
        rule=next(((r,k) for token,r,k in MATCH if token in text),None)
        if not rule:continue
        role,kind=rule
        result=[]
        if role=='stairs':
            result=staircase(h,kind)
        elif role=='shade':
            if furniture is None:furniture=list(items(h,api))
            result=drape(h,furniture,kind)
        elif role=='rug':
            for room in h['里面'][0]['房间']:
                rug=room.get('地毯')
                if isinstance(rug,dict) and '范围' in rug:
                    a,b,c,d=rug['范围']
                    if c-a<.28 or d-b<.24:continue
                    if any('范围' in q and q['范围'][0]-.07<a+.089<q['范围'][2]+.07 and q['范围'][1]-.07<b+.081<q['范围'][3]+.07 for q in room.get('家具',[])):continue
                    result.append([PREFIX+kind,a+.089,room.get('抬高',0)+.021,-b-.081,0])
                    break
        else:
            if furniture is None:furniture=list(items(h,api))
            options=[r for r in furniture if matches(r[0].get('东西',''),role) and id(r[0]) not in used]
            if '窗' in text:
                options.sort(key=lambda r:r[6])
                options=[r for r in options if r[6]<9.]
            if role=='stool' and '矮' in text:options.sort(key=lambda r:r[0].get('高',1))
            if kind=='fresh':options.sort(key=lambda r:abs(r[4]))
            if kind=='patch':options.sort(key=lambda r:r[0].get('高',1))
            all_seats=any(tok in text for tok in ('每张椅','每只枕头','椅垫都是','床头都有','每床被','绕过每一张椅子'))
            for row in options:
                sub=kind
                if kind=='cloth0':sub='cloth'+str(len(result)%8)
                if kind=='fur' and not result and '客人' in text:sub='dense'
                before=len(result)
                point_detail(result,role,sub,row,api)
                if len(result)==before:continue
                used.add(id(row[0]))
                if kind=='cloth0' or '两张椅子' in text or '两把一样' in text:
                    if len(result)==2 and not all_seats:break
                elif not all_seats:break
        if not result:continue
        rows.extend(result)
        for r in result:counters[r[0]]+=1
        line[3]='已放置局部细节'

"""Fenglin narrow town houses, dye lofts and the riverside galleries."""
import json
from math import ceil,cos,pi
from random import Random
import shapely as sh
from mesh import Frame,shade
import architecture as site
import _reg_streetcraft as craft
from architecture import quad,trim,layer,cut,along,edges,landing
from _reg_streets import showcase

RIVER={'枫川东岸','枫川西岸','河沿'}
WEAVE={'织布街','寺前街'}
TILE=('66789a','5f7194','7383a2')
DYE=('e2603f','c93f45','f0a23c','3f6fa8','5d8f63')
OAK='6b4636'
PAPER='fff3d6'
LIME='fffaf0'
ridges={}
patches=[]
verandas=[]
lamps=[]
def configure(d,houses,surfaces):
    global water
    water=sh.union_all([sh.geometry.shape(t['geometry'])for t in json.loads((d/'水面.geojson').read_text('utf-8-sig'))['features']])
    ridges.clear()
    patches.clear()
    verandas.clear()
    lamps.clear()


def river_edge(p,g):
    if p['kind']!='machiya' or g.distance(water)>11.:return None
    bank=min((e for e in edges(g) if e.length>2.7),
             key=lambda e:e.interpolate(.5,normalized=True).distance(water),default=None)
    if bank is None or bank.interpolate(.5,normalized=True).distance(water)>11.3:return None
    return bank


def screen(f,x,w,h=1.502,H=1.442,light=False,pitch=.186):
    """Recessed paper, paired rails and a projecting dark wood grid."""
    if w<.39:return
    q=layer(f,'Timber')
    trim(q,x,.006,h,w,H,.06,'563928')
    quad(layer(f,'Windows' if light else 'Paint'),x,.072,h,w-.121,H-.136,PAPER if light else 'ac9f8a')
    n=max(3,round(w/pitch))
    for j in range(1,n):
        u=x+w*(j/n-.5)
        quad(q,u,.083,h,.046 if j%5 else .086,H-.043,OAK)
    quad(q,x,.094,h+H*.216,w,.035,OAK)
    if H>1.21:trim(q,x,.008,h-H*.5,w+.072,.086,.137,'77523e')


def panel_door(f,w,tone,garage=False):
    h=2.552 if garage else 2.32
    q=layer(f,'Timber')
    quad(q,0,.019,h/2,w+.199,h+.156,'442f26',True)
    quad(q,0,.034,h/2,w,h,tone)
    for j in (-1,1):trim(q,j*(w/2+.049),0,h/2,.099,h+.086,.129,OAK)
    if garage:
        for i in range(ceil(w/.173)):
            quad(q,w*((i+.5)/ceil(w/.173)-.5),.055,h/2,.024,h,'4e3328')
        for h1 in (.117,1.808,2.441):quad(q,0,.057,h1,w,.104,'573629')
        if w>1.6:screen(q,0,w-.115,2.129,.515,False,.255)
    else:
        screen(q,0,w-.106,1.523,1.32,False,.129)
        for j in (0,1):
            quad(q,0,.067,.163+j*.526,w-.025,.067,'573629')
        if w>1.51:trim(q,0,.065,h*.5,.059,h,.046,OAK)
        trim(q,w*.36,.04,1.119,.049,.265,.091,'af8551')


def lantern(f,x):
    q=layer(f,'Timber')
    q.b(x,.264,2.422,.049,.529,.059,OAK)
    light=layer(q,'Windows')
    light.rod((x,.424,1.974),(x,.424,2.379),.161,PAPER,n=8)
    for h in (1.96,2.396):
        q.rod((x,.424,h-.018),(x,.424,h+.018),.144,'694533',n=8)


def veranda(edge,k,height,z):
    w=edge.length-.066
    f=along(edge,height,'Timber').sub(edge.length/2,0)
    verandas.append((k,f.x,f.y,height))
    f.b(0,.568,-.088,w,1.166,.16,'8d6349',True)
    for y in (.263,.553,.843,1.102):f.b(0,y,-.005,w,.018,.008,'574434')
    for sign in (-1,1):
        x1,x2=.754*sign,(w/2-.068)*sign
        n=max(1,ceil(abs(x1-x2)/2.276))
        for j in range(n+1):
            x=x1+(x2-x1)*j/n
            bot=min(-.614,z(*f.at(x,1.061)[:2])-height-.393)
            f.b(x,1.061,(.974+bot)/2,.108,.112,.974-bot,OAK,True)
        for h in (.309,.887):f.b((x1+x2)/2,1.061,h,abs(x1-x2),.069,.073,'7b5340')
    panel_door(f,1.236,'9a7354')


def barge(f,w,c,depth=.626,sag=0):
    """The shopfront drip roof is separate from the main, tiled slopes."""
    q=layer(f,'Roofs')
    y=depth
    a,b=-w/2,w/2
    q.q((a,.016,2.982),(b,.016,2.982),(b,y,2.75),(a,y,2.75-sag),c)
    q.q((a,y,2.75-sag),(b,y,2.75),(b,y,2.646),(a,y,2.646-sag),shade(c,.717))
    q=layer(f,'Timber')
    for j in range(ceil(w/2.799)+1):
        t=j/ceil(w/2.799)
        x=(w-.383)*(t-.5)
        q.rod((x,0,2.443),(x,y*.9,2.732-sag*(1-t)),.046,OAK,n=4)


def skeins(f,x,w,k,rng):
    q=layer(f,'Timber')
    q.b(x,.316,3.03,w,.703,.123,'74513c')
    for y in (3.251,3.885,4.186):
        q.b(x,.61,y,w,.063,.061,OAK)
    n=ceil(w/2.261)
    for j in range(n+1):
        q.b(x+w*(j/n-.5),.608,3.638,.071,.077,1.34,OAK)
    cloth=layer(f,'Paint')
    count=int((w-.187)/.21)
    dye=k
    for j in range(count):
        u=x+(j-(count-1)*.5)*.21
        if j%5==0:dye+=rng.choice((1,2,3))
        if j%7==0 and k%3:continue
        h=rng.uniform(3.298,3.544)
        tone=shade(DYE[dye%5],rng.uniform(.9,1.075))
        cloth.q((u-.086,.567,4.212),(u+.086,.567,4.212),(u+.087,.682,4.193),(u-.087,.682,4.193),tone)
        cloth.q((u-.086,.683,4.199),(u+.086,.683,4.199),(u+.082,.729,h),(u-.072,.729,h-.027),tone)
        quad(cloth,u-.033,.743,h+.058,.013,.115,shade(tone,.794))


def monitors(f,H,w,d,k,night,repair,drop):
    """Paper sides and glazing bars set on the two faces of the tiles."""
    cap=layer(f,'Roofs')
    wood=layer(f,'Timber')
    grid=layer(f,'Windows' if night else 'Paint')
    for s in (-1,1):
        q=wood.sub(s*w,0,0,-s*pi/2)
        quad(q,0,0,H+.319-drop/2,2*d,.822+drop,OAK)
        quad(layer(q,grid.key),0,.015,H+.294,2*d-.093,.694,PAPER)
        n=max(4,round(2*d/.407))
        for i in range(1,n):
            quad(q,(i/n-.5)*2*d,.029,H+.31,.057,.74,OAK)
        if repair and s>0:
            layer(q,'Paint').q((-.471,.041,H+.461),(-.423,.041,H+.047),(.27,.041,H+.099),(.214,.041,H+.537),DYE[(k+1)%5])
        wood.q((-w,s*d,H-drop-.092),(w,s*d,H-drop-.092),(w,s*d,H+.711),(-w,s*d,H+.711),'785339')
        wood.tri((-w,s*d,H+.699),(w,s*d,H+.699),(0,s*d,H+.937),'8a6250')
        cap.q((s*(w+.174),d+.148,H+.671),(s*(w+.174),-d-.148,H+.671),
              (0,-d-.148,H+.93),(0,d+.148,H+.93),'586880')
    layer(f,'Paint').b(0,0,H+.942,.136,d*2+.362,.1,LIME)
    ridges[k]=(f.x,f.y,f.h+H+.94,night)
    if repair:patches.append(k)


def canopy(f,w,d,h,H,c,col,sky,k,rng,z,damaged=False,court=False):
    """Local X is across the tiles, +Y points towards the decorated gable."""
    x=w/2
    y=d/2
    X=x if court else x+.214
    Y=y if court else y+.174
    e=h+.149-(H-h-.149)*(X/x-1)
    slump=.422 if damaged else 0.
    for sign in (-1,1):
        A=(sign*X,Y,e-(slump if sign<0 else 0))
        B=(sign*X,-Y,e)
        C=(0,-Y,H)
        D=(0,Y,H)
        if damaged and sign<0:
            def tile(i,j):
                u=i/8
                v=j/14
                return -X*(1-u),Y*(1-2*v),e+(H-e)*u-slump*(1-u)**3*(1-v)**5
            for i in range(8):
                for j in range(14):
                    new=1<=i<=3 and 1<=j<=3
                    f.q(tile(i,j),tile(i,j+1),tile(i+1,j+1),tile(i+1,j),shade('879ec2' if new else c,.965+.049*rng.random()))
            for j in range(14):
                a,b=tile(0,j),tile(0,j+1)
                f.q(a,b,(*b[:2],b[2]-.142),(*a[:2],a[2]-.142),'515f79')
            for i in range(8):
                a,b=tile(i,0),tile(i+1,0)
                f.q(a,b,(*b[:2],b[2]-.143),(*a[:2],a[2]-.143),OAK)
        else:
            f.q(A,B,C,D,c)
            f.q(A,B,(*B[:2],B[2]-.147),(*A[:2],A[2]-.147),shade(c,.761))
        layer(f,'Timber').q(*[(*v[:2],v[2]-.151) for v in (A,B,C,D)],'735140')
        a=f.sub(0,sign*y,0,pi if sign<0 else 0,'Walls')
        a.tri((-x,0,h-.058),(x,0,h-.058),(0,0,H-.031),col)
        for m in (-1,1):
            if damaged and m<0 and sign>0:continue
            f.q((m*X,sign*Y,e),(0,sign*Y,H),(0,sign*Y,H-.146),(m*X,sign*Y,e-.146),'524339')
        if H-h>1.661:
            q=layer(a,'Timber')
            quad(q,0,.013,(h+H-.18)/2,.096,H-h-.18,OAK)
            if w>3.33:
                quad(q,0,.019,h+.514,w*(1-.546/(H-h)),.063,OAK)
    ridge=layer(f,'Paint')
    if sky and d>3.22:
        length=min(d*.31,3.956)
        half_width=min(.649,w*.117)
        monitors(f,H,half_width,length,k,rng.random()<.494,k in PATCHES,half_width*(H-e)/X)
        for s in (-1,1):
            ridge.b(0,s*(Y+length)/2,H+.029,.203,Y-length+.04,.178,LIME)
    else:ridge.b(0,0,H+.029,.203,2*Y+.057,.178,LIME)
    if damaged:
        for x1,y1,u,v in ((-x+.27,Y+.173,-x+.136,Y+.52),(-x+.772,Y+.206,-x+.393,Y+.503)):
            base=z(*f.at(x1,y1)[:2])-f.h
            layer(f,'Timber').rod((x1,y1,base-.062),(u,v,2.523),.062,'9c7854',n=7,solid=True)


PATCHES={9935,9974,6680}


def roofs(p,info,h,total,col,c,rng,z,has_gable,sky):
    k=p['id']
    for j,a in enumerate(p['parts']):
        f=Frame(a['x'],a['y'],info['base'],a['angle'],'Roofs')
        w,d=a['w'],a['d']
        # Orient the main wing and each annexe independently.
        if j or p['kind']!='machiya':
            gable=True
            if w>d:f=f.sub(0,0,0,pi/2);w,d=d,w
        else:
            gable=has_gable
            if abs(cos(f.a-info['f'].a))<.7 and not p.get('court'):
                f=f.sub(0,0,0,pi/2);w,d=d,w
            if cos(f.a-info['f'].a)<0:f=f.sub(0,0,0,pi)
        H=total if j==0 else min(total-.143,h+.503+min(w,d)*.27)
        parts=[(0,d)]
        if k==6696:f=info['f'].sub(-1.95,-d/2,key='Roofs')
        if not j and ('court' in p or k==6696):
            y=d/2-9.5 if k==6696 else 0
            for sign in (-1,1):
                end=f.sub(0,y+sign*1.196,0,pi if sign>0 else 0,'Walls')
                quad(end,0,0,h*.5,w,h,col,True)
                screen(end,0,w*.694,1.49,1.621,False,.255)
            f.sub(0,y,key='Stone').b(0,0,-.083,w,2.403,.161,'c2ac91')
            parts=[((y+1.2+d/2)/2,d/2-y-1.2),((y-1.2-d/2)/2,d/2+y-1.2)]
        for index,(u,span) in enumerate(parts):
            q=f.sub(0,u,0,0 if gable else pi/2)
            X,Y=(w,span)if gable else (span,w)
            canopy(q,X,Y,h,H,c,col,sky and not j and not index,k,rng,z,k==10002,len(parts)>1)


def shell(p,g,info,h,n,col,c,rng,z,bank,loft):
    k=p['id']
    base=info['base']
    f=info['f']
    shed=p['kind']=='shed'
    for edge in edges(g):
        L=edge.length
        main=edge==info['edge']
        back=edge==bank
        q=along(edge,base,'Timber')
        a=edge.project(sh.Point(f.x,f.y))
        wall=[(0,L)]
        slots=[(.159,L-.159)]
        for l,r,aux in info['reserved'].get(edge,()):
            slots=cut(slots,l,r)
            if not aux:continue
            tag,u,w=aux
            if main and l<a<r and tag=='gdoor':
                site.folding_gate(q,u,w,a,info['width'])
            else:
                panel_door(q.sub(u,0),w,'875b42',tag=='gdoor')
                if tag=='bstep':landing(q.sub(u,0),w,z,back=True)
        if main and info['shop']:
            for l,r in info['bays']:
                wall=cut(wall,a+l,a+r)
                showcase(q.sub(a+(l+r)/2,0),r-l,OAK)
                quad(layer(q,'Walls'),a+(l+r)/2,0,(h+2.391)/2,r-l,h-2.391,col,True)
        low=min(-.292,min(z(*q.at(t,0)[:2])for t in (0,L*.5,L))-base-.208)
        foot=.067 if edge in info['reserved'] else .243
        quad(layer(q,'Stone'),L/2,0,(low+foot)/2,L,foot-low,'a59d8e',True)
        for l,r in wall:
            if r-l<.008:continue
            quad(layer(q,'Walls'),(l+r)/2,0,(h+foot)/2,r-l,h-foot,col,True)
        if L<.411:continue
        if back:
            veranda(edge,k,base,z)
            slots=cut(slots,L/2-.86,L/2+.86)
        public=main or back or p['kind'] in ('school','hospital','station')
        if not public and not site.free(q,L*.5,.68,k):continue
        if p['kind']!='ware':
            for l,r in slots:
                if r-l<.211 or main and info['shop']:continue
                top=.72 if public else 1.226 if not shed else 1.566
                quad(q,(l+r)/2,.01,(top+foot)/2,r-l,top-foot,'8a6250')
                quad(q,(l+r)/2,.024,top,r-l,.067,OAK)
        if not shed and p['kind']!='ware':
            quad(q,.066,.023,h*.5,.116,h,OAK)
            quad(q,L/2,.017,2.734,L,.143,OAK)
        if not (main and info['shop']) and not shed:
            for l,r in slots:
                if r-l<.717:continue
                if main and r-l>1.64 and (k+round(l))%5==2 and site.free(q,(l+r)/2,.47,k):
                    craft.sill(q,(l+r)/2,.72,min(1.51,r-l-.18),k)
                if public:
                    count=max(1,round((r-l)/3.356))
                    for i in range(count):
                        screen(q,l+(r-l)*(i+.5)/count,(r-l)/count-.086,
                               1.535,1.56,rng.random()<.256,.172 if main else .246)
                elif r-l>2.282:
                    screen(q,.5*(r+l),1.04,1.901,.716,False,.224)
        if shed:continue
        if public and L>2.:
            for j in range(1,n+int(loft)):
                z0=3*j
                if h-z0<1.034:continue
                quad(q,L/2,.017,z0,L,.143,OAK)
                count=max(1,round(L/3.296))
                for i in range(count):
                    screen(q,(i+.5)*L/count,min(2.162,L/count-.363),
                           (h+z0)/2 if j==n else z0+1.473,
                           min(1.375,h-z0-.536),rng.random()<.274,.243)
    panel_door(f,info['width'],info['color'],info['width']>2.68)
    landing(f,info['width'],z,info['shop'])
    if p['kind']!='machiya':return
    w=info['edge'].length
    x=w/2-info['edge'].project(sh.Point(f.x,f.y))
    barge(f.sub(x,0),w+.117,c,.59 if k==6696 else .786,.227 if k==10002 else 0)
    street=p.get('street')
    if k not in (6696,10002) and info['width']<2.35 and (info['shop'] or (street in WEAVE and k%3!=1) or k%9==3):
        craft.linen(f,info['width'],k)
    if (loft or n>1) and h>4.212 and w>3.436 and k!=10002 and rng.random()<(.713 if street in WEAVE else .118):
        skeins(f,x,min(w-.539,5.843),k,rng)
    if street=='花见小路' or k==2428 or not info['shop'] and k%11==7:
        u=info['width']/2+.369
        if info['right']<-info['left']:u=-u
        lantern(f,u)
        lamps.append(k)


def civic(p,g,info,total,z,c):
    k=p['id']
    f=Frame(h=info['base']+total,key='Stone')
    f.flat(g,0,'a59c8c',True)
    site.fixtures(k,total,info['base'])
    for edge in edges(g):
        q=along(edge,f.h,'Stone')
        q.b(edge.length/2,0,-.194,edge.length+.024,.244,.811,'cfbea1')
    if k==2347:
        # Surveyed pad on the south ward, with the two rows of planters and
        # the panels kept at their original coordinates on the other wings.
        pad=f.sub(24073.,6544.1,0,1.569)
        pad.rod((0,0,0),(0,0,.157),6.18,'738380',n=32,solid=True)
        for j in range(32):
            q=pad.sub(0,0,0,j*pi/16,key='Paint')
            q.b(0,5.388,.174,1.088,.189,.03,LIME)
        for angle in (0,pi/2):
            layer(pad,'Paint').b(0,0,.175,4.345,1.011,.024,'efc783',rot=angle)
    else:
        for a in p['parts'][1:]:
            q=f.sub(a['x'],a['y'],0,a['angle'],'Roofs')
            w,d=a['w'],a['d']
            if a['roof']=='glass':
                for j in range(12):
                    u=(j/12-.5)*w
                    v=u+w/12
                    for sign in (-1,1):
                        q.q((u,sign*d/2,.064),(v,sign*d/2,.064),(v,0,1.813),(u,0,1.813),'94afbc')
                        layer(q,'Iron').rod((u,sign*d/2,.083),(u,0,1.835),.066,'725c4c',n=4)
            else:
                if d>w:w,d=d,w;q=q.sub(0,0,0,pi/2)
                w/=2;d/=2
                for s in (-1,1):
                    q.q((-w,s*d,0),(-w+d,0,1.912),(w-d,0,1.912),(w,s*d,0),c)
                    q.tri((s*w,-d,0),(s*w,d,0),(s*(w-d),0,1.912),c)
                layer(q,'Paint').b(0,0,1.989,2*(w-d)+.231,.319,.164,LIME)
        north=Frame(24820.,7185.,info['base'],pi,'Timber')
        for i in range(-2,3):
            q=north.sub(3.13*i,0)
            q.b(0,.361,1.462,3.061,.524,2.934,'634a39')
            screen(q.sub(0,.634),0,2.755,1.36,2.457,True,.714)
        north.b(0,1.702,3.144,21.83,3.61,.306,OAK)
        for x in (-10,-6.25,6.25,10):
            north.b(x,3.13,1.359,.227,.242,3.424,'734632',True)
        landing(north.sub(0,.618),3.11,z)


def build(p,g,levels,z,info):
    import _reg_palace
    if _reg_palace.special(p,g,levels,z,info):return
    kind=p['kind']
    if kind in ('pdeck','kiln','greenhouse','canopy'):return site.build(p,g,levels,z)
    k=p['id']
    street=p.get('street')
    base,n,height,original,_=levels[k]
    rng=Random(k*541+258)
    home=kind=='machiya'
    bank=river_edge(p,g) if home else None
    weave=street in WEAVE
    quiet=street in ('花见小路','白川弄')
    gable=(bank is not None or k in PATCHES or k in (6696,10213,10002) or
           rng.random()<(.858 if weave or street in RIVER else .066 if quiet else .277))
    sky=home and k!=6696 and (k in (10049,10066) or k in PATCHES or rng.random()<(
            .746 if street=='织布街' else .532 if street=='寺前街' else .359 if street in RIVER else
            .044 if quiet else .18))
    if home and n==1 and k!=6696:
        t=rng.random()
        if t<.14:
            height=rng.uniform(5.541,5.896)
            n=2
        elif t<.811:height=rng.uniform(4.25,4.555)
    loft=n==1 and height>4.186
    total=max(original,height+1.328) if home else original
    if k==6696:total=5.581
    elif kind not in ('station','hospital'):total-=.119
    if home and (sky or n!=levels[k][1] or total+.119>original+.05):
        import reg_homes
        a=p['parts'][0]
        reg_homes.changes[k]=dict(x=a['x'],y=a['y'],survey_floors=levels[k][1],floors=n,
            survey_height=original,height=round(total+(.992 if sky else .119),3))
    c='55595f' if k==6696 else rng.choice(TILE)
    col='fbf4e4' if kind=='ware' else rng.choice(('efdfc2','eddab8','fbf4e4'))
    if k in (13306,2347):
        import reg_homes
        a=p['parts'][0]
        reg_homes.changes[k]=dict(x=a['x'],y=a['y'],survey_floors=n,floors=n,
           survey_height=original,height=round(total+(2.071 if k==13306 else .537),3))
        height=total-.127
    shell(p,g,info,height,n,col,c,rng,z,bank,loft)
    if k in (2347,13306):return civic(p,g,info,total,z,c)
    roofs(p,info,height,total,col,c,rng,z,gable,sky)
    if k in (2344,2345,2346):
        q=info['f']
        side=min(10.,info['right']-.334,-info['left']-.334)
        if side>1.88:
            q.b(0,.657,2.847,2*side,1.478,.186,OAK)
            for x in (-side,side):
                q.b(x,1.334,1.222,.152,.165,3.259,OAK,True)

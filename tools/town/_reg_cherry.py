"""Spring town houses. Units are metres, frontages look along local +Y."""
import json
from math import ceil,cos,pi,sin,tau
from random import Random
import shapely as sh
from mesh import Frame,shade
import architecture as site
import _reg_streetcraft as craft
from architecture import layer,along,edges,cut,trim,quad,landing

CLOTH='fffaf0'
COPPER=('a3c9bd','93bdb2','b6d3c6')
SEAM='7aa59b'
NEW='cfa58c'
OAK='a87a58'
PINE='d8ae82'
PINK=('ffcfdb','ffe1e8','ffbccd')
basins={}
patches=[]
lamps=[]
drain_repair=None


def configure(d,topo,houses,objects):
    global blocked,occupied,sidewalk,drain_repair
    def features(name):
        src=json.loads((d/(name+'.geojson')).read_text(encoding='utf-8-sig'))
        return [(r['properties'],sh.geometry.shape(r['geometry'])) for r in src['features']]
    # Keep the stone feet out of the road and all mapped vehicle entrances.
    paved=features('路面')
    sidewalk=sh.STRtree([g for p,g in paved if p.get('material')=='人行道石板'])
    areas=[g for p,g in paved if p.get('material')!='人行道石板']
    areas.extend(g for p,g in features('地块') if p['kind'].startswith('dv') or
                  p['kind'] in ('parking','pkwalk','step','platform'))
    blocked=sh.STRtree(areas)
    occupied=sh.STRtree([g for p,g in objects if p['kind'] not in ('bstep','gdoor','drain','curbdrop')])
    basins.clear()
    patches.clear()
    lamps.clear()
    drain_repair=None


def fan(f,h,r):
    q=layer(f,'Timber')
    for i in range(10):
        a,b=i*pi/10,(i+1)*pi/10
        def p(t,u,y):
            return u*cos(t),y,h+u*sin(t)
        q.q(p(a,r,.067),p(b,r,.067),p(b,r+.077,.067),p(a,r+.077,.067),PINE)
        layer(q,'Windows').tri((0,.023,h),p(a,r,.023),p(b,r,.023),'afc1c8')
    trim(q,0,.031,h,r*2+.18,.082,.107,OAK)
    quad(q,0,.074,h+r*.51,.063,r,OAK)


def vault(f,w,d,h,H,col,roof,fanlight=True,patch=False):
    """Continuous rolled copper skin with standing seams and a curled gutter."""
    cover=layer(f,'Copper')
    edge='b27e61' if roof==NEW else SEAM
    X=w*.5+min(.292,w*.041)
    Y=d*.5+.236
    # A shallow elliptical arc keeps the headroom at the edge of the roof.
    n=16 if w>4.31 else 10
    theta=1.137
    arc=[]
    for j in range(n+1):
        a=theta*(2*j/n-1)
        arc.append((X*sin(a)/sin(theta),h+.106+(H-h-.106)*(cos(a)-cos(theta))/(1-cos(theta))))
    span=max(3,round(Y*2/1.047))
    split=Y*2/span
    for i,((x,u),(v,t)) in enumerate(zip(arc,arc[1:])):
        cover.q((x,-Y,u),(x,Y,u),(v,Y,t),(v,-Y,t),roof)
        if patch and n//2+1<=i<n-1:
            y=Y-split*2
            cover.q((x,y,u+.014),(x,y+split,u+.014),(v,y+split,t+.014),(v,y,t+.014),NEW)
        # One raised ribbon per transverse seam, spaced by true roof length.
        for j in range(1,span):
            y=Y-j*split
            cover.q((x,y-.021,u+.026),(x,y+.021,u+.026),(v,y+.021,t+.026),(v,y-.021,t+.026),edge)
        for s in (-1,1):
            cover.q((x,s*Y,u),(v,s*Y,t),(v,s*Y,t-.146),(x,s*Y,u-.146),edge)
            layer(f,'Timber').q((x,s*Y,u-.146),(v,s*Y,t-.146),(v,s*d/2,t-.146),(x,s*d/2,u-.146),'bf936a')
            layer(f,'Walls').tri((x,s*d/2,u-.024),(v,s*d/2,t-.024),(0,s*d/2,h-.047),col)
    for s in (-1,1):
        quad(layer(f,'Walls'),0,s*(d/2-.021),h+.016,2*X,.146,col)
        # Closed eave, with the rolled copper visible against the plaster.
        cover.rod((X*s,-Y,h+.102),(X*s,Y,h+.102),.092,edge,n=7)
        layer(f,'Timber').q((s*X,-Y,h-.051),(s*w/2,-Y,h-.051),(s*w/2,Y,h-.051),(s*X,Y,h-.051),'af8667')
        if fanlight and H-h>1.157 and w>3.173:
            fan(f.sub(0,s*d/2,0,0 if s==1 else pi),h+(H-h)*.217,min(.702,(H-h)*.384))


def paper_shop(info):
    # The original paper workshop retains its grey gable and 1 m tile hood.
    f=info['f'].sub(0,-4.7,key='Roofs')
    h,H=3.20,5.811
    for s in (-1,1):
        f.q((s*4.061,-4.944,h),(s*4.061,4.944,h),(0,4.944,H),(0,-4.944,H),'6f7d86')
        f.b(s*4.023,0,h-.052,.126,9.899,.162,OAK)
        layer(f,'Walls').tri((-3.85,s*4.7,h),(3.85,s*4.7,h),(0,s*4.7,H),'f6ead8')
        for t in (-1,1):
            f.rod((s*4.063,t*4.936,h-.054),(0,t*4.936,H-.047),.093,OAK,n=4)
    f.rod((0,-4.984,H),(0,4.984,H),.089,'59656c',n=6)
    q=layer(info['f'],'Roofs')
    q.q((-3.927,0,2.992),(3.927,0,2.992),(3.927,1.,2.691),(-3.927,1.,2.691),'6f7d86')
    q.b(0,.977,2.641,7.899,.067,.115,'59656c')
    for j in range(5):
        x=(j-2)*1.844
        layer(q,'Timber').rod((x,0,2.415),(x,.897,2.667),.056,OAK,n=4)


def ribbon(f,x,w,h,H,ground,lit):
    q=layer(f,'Timber')
    trim(q,x,.006,h,w,H,.076,OAK)
    quad(layer(f,'Windows' if lit else 'Paint'),x,.091,h,w-.121,H-.129,CLOTH if lit else '91a8b6')
    n=max(2,round(w/(.161 if ground else .736)))
    for j in range(1,n):
        u=x+w*(j/n-.5)
        quad(q,u,.106,h,.05 if ground else .059,H-.067,PINE if j%5 else OAK)
    if not ground:
        quad(q,x,.106,h+H*.267,w,.032,PINE)
    trim(q,x,.036,h-H*.5,w+.079,.087,.133,'c39770')


def joinery(f,w,wide=False):
    q=layer(f,'Timber')
    h=2.532 if wide else 2.306
    quad(q,0,.037,h*.5,w+.176,h+.126,'886143',True)
    quad(q,0,.049,h*.5,w,h,'c3966b')
    for s in (-1,1):
        trim(q,s*(w/2+.049),0,h*.5,.102,h+.076,.144,OAK)
    if wide:
        for i in range(ceil(w/.218)):
            quad(q,w*((i+.5)/ceil(w/.218)-.5),.066,h*.5,.022,h,OAK)
        ribbon(q,0,w-.152,1.972,.482,False,False)
    else:
        ribbon(q,0,w-.126,1.563,1.23,True,False)
        trim(q,w*.334,.043,1.08,.058,.232,.122,'725039')
    for b in (.211,.697):quad(q,0,.076,b,w,.049,OAK)
    trim(q,0,.006,h+.082,w+.31,.116,.169,PINE)


def counter(f,w):
    """Open sliding shutters with a 60 cm display shelf."""
    q=layer(f,'Timber')
    q.b(0,-.282,.551,w,1.174,.098,PINE,True)
    q.b(0,-.097,.253,w,.247,.532,OAK,True)
    q.b(0,-.446,2.382,w,.988,.141,'bc9069')
    quad(q,0,-.875,1.439,w,1.964,'73523c',True)
    for s in (-1,1):
        u=s*w/2
        q.q((u,.026,.582),(u,-.898,.582),(u,-.898,2.403),(u,.026,2.403),'bd9267')
        trim(q,u,-.088,1.225,.082,2.463,.211,'a77a54')
        # Stacked leaves slid to the ends of the opening.
        if w>1.074:trim(q,u-.043*s,.011,1.456,.053,1.679,.089,PINE)
    trim(q,0,.023,2.396,w+.063,.105,.156,PINE)


def lantern(f,x):
    q=layer(f,'Timber')
    q.b(x,.313,2.566,.067,.633,.076,OAK)
    q.b(x,.54,2.432,.038,.043,.277,OAK)
    layer(q,'Windows').ball(x,.54,2.18,.194,CLOTH,rz=1.09,n=9)
    for h in (1.976,2.369):q.rod((x,.54,h-.021),(x,.54,h+.021),.083,'94644e',n=6)


def receiving_bowl(f,z,h,spout,repair,rng):
    """The drain lands over a woven basket resting in the lip of a stone bowl."""
    low=z(f.x,f.y)-f.h
    rim=low+rng.uniform(.318,.473)
    rock=layer(f,'Stone')
    r=rng.uniform(.262,.309)
    stone=rng.choice(('aaa39e','a8a3a0','989692'))
    rock.rod((0,0,low-.128),(0,0,rim-.094),.786*r,stone,.949*r,10,True)
    def collar(q,bottom,top,r1,r2,tone,count=12):
        for j in range(count):
            a=j*tau/count
            b=(j+1)*tau/count
            q.q((r1*cos(a),r1*sin(a),bottom),(r1*cos(b),r1*sin(b),bottom),
                (r2*cos(b),r2*sin(b),top),(r2*cos(a),r2*sin(a),top),tone)
    collar(rock,rim-.094,rim,.949*r,r,stone)
    collar(rock,rim,rim,r,r*.739,'c8c1b6')
    collar(rock,rim,rim-.056,r*.739,r*.707,'817b78')
    basket=layer(f,'Props')
    collar(basket,rim-.044,rim+.167,r*.54,r*.763,'ad7543')
    for i in range(3):
        radius=(.566+i*.094)*r
        collar(basket,rim+i*.07,rim+.019+i*.07,radius,radius+.008,'d6ad73')
    basket.rod((0,0,rim-.043),(0,0,rim-.026),r*.537,'85603e',n=10)
    petals=layer(f,'Petal')
    petals.ball(0,0,rim+.154,r*.719,rng.choice(PINK),rz=.386,n=8)
    for j in range(13):
        a=j*2.399
        x=r*.542*cos(a)
        y=r*.542*sin(a)
        petals.tri((x-.042,y,rim+.189),(x+.033,y-.049,rim+.211),(x+.019,y+.038,rim+.224),rng.choice(PINK))
    pipe=layer(f,'Copper')
    sx,sy,sz=spout
    pipe.rod((sx,sy,sz),(.0,-.131,h-.186),.085,SEAM,.051,n=6)
    pipe.rod((0,-.131,h-.189),(0,-.131,rim+.898),.049,SEAM,n=7)
    for t in range(1,max(2,round(h/1.56))):
        y=1.629*t
        pipe.b(0,-.222,y,.137,.246,.066,'628c87')
    if repair:
        timber=layer(f,'Timber')
        timber.rod((0,-.131,rim+.961),(0,.036,rim+.501),.071,'b5a452',.078,8)
        for i in range(3):
            v=-.126+i*.064
            b=rim+.921-i*.172
            timber.rod((0,v,b),(0,v+.008,b-.026),.084,'8e7635',n=8)
    else:
        pipe.rod((0,-.131,rim+.906),(0,-.131,rim+.591),.049,SEAM,n=7)
        pipe.rod((0,-.131,rim+.606),(0,.028,rim+.535),.049,SEAM,n=7)


def downpipe(p,info,h,gutters,z,rng):
    global drain_repair
    k=p['id']
    f=info['f']
    wall=info['edge']
    centre=wall.project(sh.Point(f.x,f.y))
    court=p.get('street')=='庭院街'
    if info['shop'] or (not court and rng.random()>.884):return
    # Cheeks of the entrance and the garage are reserved before considering
    # an outlet. Test a 70 cm footprint, including clearance around its rim.
    limits=[(-centre+.363,wall.length-centre-.363)]
    for l,r,_ in info['reserved'][wall]:
        limits=cut(limits,l-centre-.482,r-centre+.482)
    limits=cut(limits,-1.254,1.254)
    for left,right in sorted(limits,key=lambda v:v[0] if k%2 else -v[1]):
        if right-left<.052:continue
        sign=1 if left>0 else -1
        x=right if sign>0 else left
        for j in range(min(8,ceil((right-left)/.207))):
            u=x-sign*j*.207
            q=f.sub(u,.348)
            pt=sh.Point(q.x,q.y)
            if len(blocked.query(pt,predicate='dwithin',distance=.342)):continue
            if len(sidewalk.query(pt,predicate='intersects')):
                # A small stone basin can sit on the wall side of a broad
                # sidewalk if it leaves a continuous 1.2 m walking lane.
                far=sh.Point(q.at(0,1.528)[:2])
                if not len(sidewalk.query(far,predicate='intersects')):continue
            if len(occupied.query(pt,predicate='dwithin',distance=.524)):continue
            if any(site._owners[i]!=k for i in site._footprints.query(pt,predicate='dwithin',distance=.342)):continue
            if any((x1-q.x)**2+(y1-q.y)**2<.639 for x1,y1,_ in basins.values()):continue
            # Snap each outlet to the actual gutter, including houses with
            # a recessed doorway and a projecting wing on the street.
            run=min(gutters,key=pt.distance)
            if run.distance(pt)>2.541:continue
            tip=run.interpolate(run.project(pt))
            dx=tip.x-q.x
            dy=tip.y-q.y
            spout=(dx*q.c+dy*q.s,dy*q.c-dx*q.s,h+.072)
            repair=court and drain_repair is None
            receiving_bowl(q,z,h,spout,repair,rng)
            basins[k]=(q.x,q.y,z(q.x,q.y))
            if repair:drain_repair=k
            return


def facade(p,g,info,n,h,col,z,rng):
    base=info['base']
    k=p['id']
    front=info['f']
    shed=p['kind']=='shed'
    for edge in edges(g):
        q=along(edge,base,'Timber')
        L=edge.length
        main=edge==info['edge']
        x=edge.project(sh.Point(front.x,front.y))
        taken=info['reserved'].get(edge,())
        slots=[(.139,L-.139)]
        wall=[(0,L)]
        for a,b,aux in taken:
            slots=cut(slots,a,b)
            if not aux:continue
            tag,u,w=aux
            if main and tag=='gdoor' and a<x<b:site.folding_gate(q,u,w,x,info['width'])
            else:
                joinery(q.sub(u,0),w,tag=='gdoor')
                if tag=='bstep':landing(q.sub(u,0),w,z,back=True)
        low=min(-.242,min(z(*q.at(t,0)[:2])for t in (0,L/2,L))-base-.213)
        foot=.027 if taken else .251
        quad(layer(q,'Stone'),L/2,0,(low+foot)/2,L,foot-low,'b6aca2',True)
        shop=info['shop'] and main
        if shop:
            for l,r in info['bays']:
                wall=cut(wall,l+x,r+x)
                counter(q.sub(x+(l+r)/2,0),r-l)
                quad(layer(q,'Walls'),x+(l+r)/2,0,(h+2.396)/2,r-l,h-2.396,col,True)
        for l,r in wall:
            if r-l>.01:quad(layer(q,'Walls'),(l+r)/2,0,(h+foot)/2,r-l,h-foot,col,True)
        if L<.456 or not main and not site.free(q,L*.5,.627,k):continue
        quad(q,.067,.048,h*.5,.118,h,OAK)
        if not shop:
            for l,r in slots:
                if r-l<.205:continue
                top=.847 if main else 1.16
                quad(q,(l+r)/2,.015,(top+foot)/2,r-l,top-foot,'c99e78')
                quad(q,(l+r)/2,.021,top,r-l,.071,OAK)
                if not main:
                    count=ceil((r-l)/.349)
                    for j in range(1,count):
                        quad(q,l+(r-l)*j/count,.018,(top+foot)/2,.016,top-foot,'b78a65')
                if shed or r-l<.79:continue
                if main:
                    if r-l>1.43 and (k+round(l))%3==1 and site.free(q,(l+r)/2,.49,k):
                        craft.sill(q,(l+r)/2,.819,min(1.45,r-l-.13),k)
                    count=max(1,round((r-l)/4.642))
                    for j in range(count):
                        ribbon(q,l+(r-l)*(j+.5)/count,(r-l)/count-.073,1.604,1.494,True,k%5==2)
                elif r-l>2.18:
                    ribbon(q,(l+r)/2,1.224,1.892,.828,True,k%5==1)
        if main:
            quad(q,L/2,.061,2.568,L,.127,PINE)
            quad(q,L-.057,.054,h*.5,.109,h,OAK)
        if n>1:
            quad(q,L/2,.03,2.984,L,.097,'c69971')
            if L>1.587 and main:
                ribbon(q,L/2,L-.534,3.957,1.091,False,k%4 in (0,2))
            elif L>3.44:
                count=max(1,round(L/5.339))
                for i in range(count):
                    ribbon(q,L*(i+.5)/count,1.632,4.107,.892,False,k%3==0)
    if not shed and not info['shop'] and k%6==2 and info['width']<2.2:
        craft.linen(front,info['width'],k,True)
    joinery(front,info['width'],info['width']>2.636)
    landing(front,info['width'],z,info['shop'])
    if p.get('street') in ('茶屋街','灯笼巷') or info['shop'] and k%3==0:
        offset=info['width']/2+.348
        if info['right']<-info['left']:offset=-offset
        lantern(front,offset)
        lamps.append(k)


def shelter(a,base,h,H,colour):
    f=Frame(a['x'],a['y'],base,a['angle'],'Timber')
    w,d=a['w'],a['d']
    if w>d:
        f=f.sub(0,0,0,pi/2)
        w,d=d,w
    count=max(1,ceil(d/4.39))
    for side in (-1,1):
        x=side*(w/2-.136)
        f.b(x,0,h-.134,.198,d,.236,OAK)
        for j in range(count+1):
            y=(d-.32)*(j/count-.5)
            f.b(x,y,h/2-.179,.148,.156,h+.358,'bd9266',True)
            f.rod((x,y,h-.774),(x*.669,y,h-.066),.064,OAK,n=4)
            if side>0:f.b(0,y,h-.146,w,.145,.166,PINE)
    vault(f,w,d,h,H,'fbf4e8',colour,False)


def build(p,g,levels,z,info):
    import _reg_sights
    if _reg_sights.special(p,g,levels,z,info):return
    k=p['id']
    kind=p['kind']
    if kind in ('pdeck','footbridge','greenhouse'):return site.build(p,g,levels,z)
    base,n,h,H,_=levels[k]
    rng=Random(841*k+73)
    a=p['parts'][0]
    col=rng.choice(('fbf4e8','f6ead8','fffbf4'))
    copper=NEW if a['color']=='#cfa58c' else rng.choice(COPPER)
    if kind=='canopy' or k in (13174,13175,13176,13177):
        return shelter(a,base,h,H,copper)
    home=kind=='machiya'
    if home and n==1 and k!=4870:
        if rng.random()<.711 or p.get('use')=='楼下店铺，楼上住家':
            import reg_homes
            n=2
            h=rng.uniform(5.362,5.864)
            H=h+max(1.754,H-3.20)
            reg_homes.changes[k]=dict(x=a['x'],y=a['y'],survey_floors=1,floors=2,
                                       survey_height=levels[k][3],height=round(H,3))
    facade(p,g,info,n,h,col,z,rng)
    if k==4870:return paper_shop(info)
    end_on=rng.random()<.624
    gutters=[]
    for j,v in enumerate(p['parts']):
        f=Frame(v['x'],v['y'],base,v['angle'],'Timber')
        w,d=v['w'],v['d']
        if j or not home:
            if w>d:w,d=d,w;f=f.sub(0,0,0,pi/2)
        else:
            if abs(cos(info['f'].a-f.a))<.707:
                f=f.sub(0,0,0,pi/2);w,d=d,w
            if cos(info['f'].a-f.a)<0:f=f.sub(0,0,0,pi)
            if not end_on:
                f=f.sub(0,0,0,pi/2);w,d=d,w
        top=H if not j else min(H-.293,h+.415+w*.267)
        repair=home and not j and k%121==6 and copper!=NEW
        vault(f,w,d,h,top,col,copper,home and not j,repair)
        if home:
            for side in (-1,1):
                x=side*(w*.5+min(.292,w*.041))
                gutters.append(sh.LineString([f.at(x,t*(d*.5+.236))[:2] for t in (-1,1)]))
        if repair:patches.append(k)
    if home:downpipe(p,info,h,gutters,z,rng)
    if k==2273:
        # The entrance projects from the high market hall on a smaller wing.
        q=info['f']
        q.b(0,.739,2.856,9.968,1.627,.156,PINE)
        for x in (-4.65,4.65):
            q.b(x,1.424,1.128,.169,.177,3.374,'ac7953',True)

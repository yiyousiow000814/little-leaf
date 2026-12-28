"""Layered street elevations, gabled halls and civic landmarks."""
from math import atan2,ceil,cos,pi,sin,tau
from random import Random
import shapely as sh
from shapely.geometry import Point,Polygon
from mesh import Frame,shade
import architecture as site
from architecture import along,edges,free,layer,trim,quad,cut,landing
from coast_homes import showcase
from _reg_clay import arch

OLD='旧城区'
FOREST='森林小镇'
SNOW='雪山村庄'
OAK='684a36'
IRON='465055'
ASHLAR='b5aa99'
STONE=('a89d8a','8f8878','a59b88','998f7f')
TILE=('8f6a52','9a7058','86807a','9b674f')


def lamp(f,tint,lit=True):
    q=layer(f,'Iron')
    q.rod((0,0,.163),(0,.295,.163),.033,IRON,n=4)
    q.rod((0,.249,.094),(0,.249,.211),.162,IRON,.033,5)
    layer(f,'PorchLight' if lit else 'Paint').rod((0,.251,-.166),(0,.251,.094),.069,tint,.108,5)
    q.rod((0,.25,-.197),(0,.25,-.135),.059,IRON,.107,5)


def clock_tower(a,base,h,total,p):
    # Square bell chamber within the original survey circle.
    f=Frame(a['x'],a['y'],base,a['angle'],'Stone')
    for z,t,w,c in ((-.77,8.02,5.38,'8e8270'),(8.02,16.886,5.01,'a49780'),(16.886,24.069,4.62,'aa9d87')):
        f.b(0,0,(z+t)/2,w*2,w*2,t-z,c,True)
        for j in range(2):f.b(0,0,t-.077-j*.166,2*w+.31-j*.23,2*w+.31-j*.23,.189,ASHLAR)
    f.b(0,0,25.506,5.46,5.46,3.14,'4d4036')
    for i in range(4):
        q=f.sub(0,0,0,i*pi/2)
        arch(q.sub(0,5.398),2.084,4.046,'4c433b',.241)
        for x in (-2,2):
            arch(q.sub(x,5.021,10.8),.621,2.197,'685b48',.115,window=True)
            q.b(x*2.019,4.04,25.564,.739,.739,3.19,'958b78')
        t=q.sub(0,4.65,20.57,key='Iron')
        t.rod((0,-.206,0),(0,.087,0),2.087,'6c5e4d',n=32)
        t.rod((0,.087,0),(0,.124,0),1.906,'ebd7ad',n=32)
        for j in range(12):
            x,u=1.603*sin(j*pi/6),1.603*cos(j*pi/6)
            t.rod((x,.124,u),(x,.212,u),.112,'514435',n=8)
        for x,u in ((-.813,.643),(.467,1.324)):t.rod((0,.23,0),(x,.23,u),.077,'524136',.049,5)
        t.rod((0,.212,0),(0,.303,0),.139,'ac813f',n=10)
        roof=layer(q,'Roofs')
        roof.tri((-4.929,4.929,h),(4.929,4.929,h),(0,0,total),'526c60')
        roof.rod((-4.929,4.929,h),(0,0,total),.081,'8a9c89',n=5)
    f.b(0,0,h-.209,9.939,9.939,.412,'a29683')


def turret(p,base,h,total):
    a=p['parts'][0]
    if p['id']==82:return clock_tower(a,base,h,total,p)
    f=Frame(a['x'],a['y'],base,a['angle'],'Stone')
    r=a['w']/2
    light=p['kind']=='lighthouse'
    f.rod((0,0,-2.75),(0,0,h),r,'d6cdb6' if light else '988c79',n=32,solid=True)
    for b in (h*.42,h-.86,h-.29):
        f.rod((0,0,b),(0,0,b+.234),r+.171,'aea48f',r+.212,32)
    for i in range(8):
        u=f.sub(0,0,0,tau*i/8).sub(0,r)
        for j in range(2 if h>9 else 1):
            quad(u,0,.022,h-2.296-3.242*j,.406,1.266,'c9b79f')
            quad(layer(u,'Windows'),0,.042,h-2.296-3.242*j,.198,1.036,'645746')
    if light:
        layer(f,'PorchLight').rod((0,0,h),(0,0,h+1.298),r*.69,'ffe5a5',n=18)
        h+=1.298
    roof=layer(f,'Roofs')
    roof.rod((0,0,h),(0,0,total),r+.436,'866453',.084,n=32)
    for j in range(8):
        t=j*tau/8
        roof.rod(((r+.436)*cos(t),(r+.436)*sin(t),h),(0,0,total),.091,'6d584c',.032,5)


def ruin_store(p,base,h,total,z,info):
    """A roof opening directly above the crack in the paired iron doors."""
    a=p['parts'][0]
    w,d=a['w']*.5,a['d']*.5
    f=Frame(a['x'],a['y'],base,a['angle'],'Stone')
    door=info['f']
    s=1 if cos(door.a-f.a)>0 else -1
    f=f.sub(0,0,0,0 if s==1 else pi)
    x=(door.x-f.x)*f.c+(door.y-f.y)*f.s
    f.b(0,0,-.446,w*2,d*2,.876,'95775d',True)
    f.b(0,-d,h/2,2*w,.21,h,STONE[2],True)
    for l,r,u in ((-w,x-2,-1),(x+2,w,1)):
        f.b((l+r)/2,d,h/2,r-l,.213,h,STONE[1],True)
        f.b(u*w,0,h/2,.192,2*d,h,STONE[2],True)
        f.tri((u*w,d,h),(u*w,-d,h),(u*w,0,total),STONE[2])
        gate=door.sub(u*2,.124,0,.082*u,key='Iron')
        gate.b(-u*.894,0,2.223,1.792,.123,4.441,'9d5239',True)
        for i in range(9):
            quad(gate,-u*(.11+i*.192),.081,2.17,.164,4.267,('975034','b87950','80645a')[i%3])
        for v in (.37,2.25,4.116):trim(gate,-u*.9,.081,v,1.806,.104,.083,'6a493d')
    f.b(x,d,(4.446+h)/2,4.033,.21,h-4.445,STONE[2],True)
    trim(door,0,0,4.603,4.78,.266,.328,OAK)
    for sign in (-1,1):
        roof=layer(f,'Roofs')
        for j in range(16):
            u=j/16
            y=sign*(d+.256)*(1-u)
            v=total*u+h*(1-u)
            bounds=[(-w-.27,w+.27)]
            if sign>0 and j in (4,5,6,7):
                bounds=cut(bounds,x-.83-.233*cos(j),x+.89+.153*sin(j*2.132))
            for l,r in bounds:
                roof.q((l,y,v),(r,y,v),(r,y-sign*(d+.256)/16,v+(total-h)/16),
                       (l,y-sign*(d+.256)/16,v+(total-h)/16),TILE[j%2])
        for j in range(-8,9,2):
            layer(f,'Timber').rod((j,d*sign,h-.16),(j,0,total-.169),.118,OAK,n=4)
    landing(door,2,z)


def hall(p,base,h,total,info,tint):
    for a in p['parts']:
        f=Frame(a['x'],a['y'],base,a['angle'],'Timber')
        w,d=a['w'],a['d']
        if d>w:f=f.sub(0,0,0,pi/2);w,d=d,w
        n=ceil(w/4.417)
        for s in (-1,1):
            f.b(0,s*d*.493,h-.144,w,.231,.294,OAK)
            for j in range(n+1):
                x=w*(j/n-.5)
                f.b(x,s*d*.493,h*.5,.195,.207,h,OAK,True)
                f.rod((x,s*d*.493,h-1.318),(x,s*d*.317,h-.041),.085,OAK,n=4)
                f.rod((x,s*d*.501,h-.02),(x,0,total-.137),.144,OAK,n=4)
                if s>0:f.b(x,0,h-.271,.177,d,.221,OAK)
    site.roofs(dict(p,parts=[dict(a,color=tint) for a in p['parts']]),base,h,total,info,'Timber',OAK,Random(p['id']))


def lantern_arch(f,w,c):
    # A segmented masonry arch over each public storefront.
    for j in range(12):
        def pt(i,t):
            a=i*pi/12
            return (.5*w+t)*cos(a),.128,2.004+(.572+t)*sin(a)
        f.q(pt(j,0),pt(j,.122),pt(j+1,.122),pt(j+1,0),shade(c,1+.042*sin(j*1.844)))


def infilled_arch(f):
    # Historic doorway bricked up and reused as a window.
    arch(f,1.377,2.289,'925f49',.171)
    for i in range(9):quad(f,0,.132,.167+.193*i,1.354,.02,'ba9982')
    site.window(f.sub(0,.112),0,1.276,.514,.589,'80706a','dcc8a3','716962',1)


def window(f,x,z,w,h,paint,frame,style,detail,flower=False):
    q=layer(f,'Paint')
    trim(f,x,0,z,w+.197,h+.218,.056,frame)
    quad(layer(q,'Windows'),x,.067,z,w,h,'859894' if style!=FOREST else '978c6e')
    quad(q,x,.078,z,.057,h+.021,frame)
    quad(q,x,.085,z+.139,w,.059,frame)
    if detail:
        trim(f,x,.006,z-h*.5-.112,w+.31,.102,.203,frame)
        if style==OLD:
            for delta in (-.292,.292):quad(q,x+delta*w,.085,z,.017,h,frame)
    if paint:
        for side in (-1,1):
            u=x+side*(w*.5+.288)
            quad(q,u,.047,z,.342,h+.118,paint)
            if detail:
                for d in (-1,1):quad(q,u,.058,z+d*.362*h,.342,.065,shade(paint,1.187))
    if flower:
        leaf=layer(f,'Shrubs')
        leaf.rod((x,.136,z-h/2-.071),(x,.132,z-h/2+.106),.089,'b15a43',.132,7)
        for m in range(7):
            u=leaf.sub(x,.144,z-h/2+.109,m*2.436)
            u.tri((-.078,0,0),(.038,.238,.188),(.086,0,0),'7b9949' if m%2 else '699057')
        leaf.ball(x,.171,z-h/2+.285,.098,'c26655',n=4)


def ornament(f,L,h,k,story,c):
    if story and k%8==1:
        wood=layer(f,'Timber')
        for i in range(ceil(L/2.414)+1):
            trim(wood,L*i/ceil(L/2.414),.01,1.487,.118,2.99,.106,OAK)
        for v in (.105,.824,2.629):trim(wood,L/2,.014,v,L,.136,.078,OAK)
    if story and k%6==4:
        for j in range(ceil(L/2.3)):
            x=L*(j+.5)/ceil(L/2.3)
            f.rod((x,.052,-.413),(x,.211,-.037),.088,'998977',.134,5)


def retaining(root,L,base,z,stone):
    # Project the foundation courses only where the rear wall is exposed.
    # Keep buttresses and coping below the doorsill.
    bays=max(1,ceil(L/2.45))
    width=L/bays
    for i in range(bays):
        centre=(i+.5)*width
        depth=base-z(*root.at(centre,.16)[:2])
        if depth<1.58:continue
        f=layer(root,'Stone')
        for j in range(ceil(depth/.48)):
            tint=shade(stone,.81+.038*((i*7+j*3)%5))
            quad(f,centre,.012,-.41-.48*j,width-.012,.463,tint)
            quad(f,centre+width*(.21 if j%2 else -.21),.019,-.41-.48*j,.019,.456,shade(stone,.67))
        f.b(centre,.036,-.114,width,.134,.144,shade(stone,1.12))
        if depth<2.54 or width<.95:continue
        x=i*width+.138
        drop=base-z(*root.at(x,.2)[:2])
        if drop>1.56:
            f.b(x,.045,-drop*.5-.24,.234,.219,drop+.12,shade(stone,.81))
            f.b(x,.074,-.297,.314,.263,.214,shade(stone,1.06))


def shared_face(p,g,base,h,floors,z,info,cfg,rng):
    """Windows and shop recesses are laid out after reserving all entrances."""
    k=p['id']
    old=cfg['style']==OLD
    front=info['f']
    trade=info['shop']
    tone=info['color']
    chapel=p['kind']=='chapel'
    for edge in edges(g):
        L=edge.length
        main=edge==info['edge']
        root=along(edge,base,cfg['walls'][0][0])
        x=edge.project(Point(front.x,front.y))
        taken=info['reserved'].get(edge,())
        free_runs=[(.137,L-.137)]
        wall_runs=[(0,L)]
        for l,r,aux in taken:
            free_runs=cut(free_runs,l-.073,r+.073)
            if not aux:continue
            tag,u,w=aux
            if tag=='gdoor':
                if main and l<x<r:site.folding_gate(root,u,w,x,info['width'])
                else:site.door(root.sub(u,0),w,shade(tone,.962),True)
            else:
                site.door(root.sub(u,0),w,tone)
                landing(root.sub(u,0),w,z,back=True)
        if main and trade:
            for l,r in info['bays']:
                wall_runs=cut(wall_runs,l+x,r+x)
                q=root.sub((l+r)/2+x,0)
                showcase(q,r-l,tone)
                if old:lantern_arch(q,r-l,ASHLAR)
        workshop=main and info.get('workshop')
        if workshop:
            half=info['width']/2
            wall_runs=cut(wall_runs,x-half,x+half)
            q=layer(front,'Timber')
            for sign in (-1,1):
                q.b(sign*(half+.054),-1.127,1.244,.122,2.31,2.493,cfg['stone'],True)
                q.b(sign*(half+.056),0,1.185,.112,.154,2.365,OAK)
            q.b(0,-1.11,-.06,half*2,2.34,.116,'a08664',True)
            q.b(0,-2.315,1.254,half*2+.132,.134,2.508,'77513a',True)
            q.b(0,-1.115,2.427,2*half+.225,2.372,.161,OAK)
            quad(root,x,0,(2.377+min(h,3))/2,half*2,min(h,3)-2.377,cfg['walls'][0][1])
        low=min(-.378,min(z(*root.at(t,0)[:2])for t in (0,L/2,L))-base-.217)
        foot=.026 if taken else cfg.get('base',.51)
        if cfg.get('stilts'):
            for j in range(ceil(L/2.24)):
                root.b(L*j/ceil(L/2.24),0,low/2,.177,.191,-low,OAK,True)
            foot=.018
            root.b(L/2,0,-.074,L,.186,.182,OAK)
        else:
            quad(layer(root,cfg.get('skirt','Stone')),L/2,0,(low+foot)/2,L,foot-low,cfg['stone'],True)
            if low< -1.68 and L>.56:
                retaining(root,L,base,z,cfg['stone'])
        for story in range(floors):
            material,c=cfg['walls'][min(story,len(cfg['walls'])-1)]
            bottom=3*story
            height=h-bottom if story==floors-1 else 3
            f=root.sub(0,0,bottom,key=material)
            if story:
                quad(f,L/2,0,height*.5,L,height,c,True)
            else:
                for a,b in wall_runs:
                    quad(f,(a+b)/2,0,(height+foot)*.5,b-a,height-foot,c,True)
                if main and trade:
                    for l,r in info['bays']:
                        quad(f,(l+r)/2+x,0,(height+2.369)*.5,r-l,height-2.369,c)
            if old:
                if story:trim(layer(f,'Stone'),L*.5,0,.012,L+.051,.168,.133,ASHLAR)
                if L>1.42:ornament(f,L,h,k,story,c)
            else:cfg['surface'](p,edge,f,story,main,L,height,foot,c,wall_runs,info)
            if main and trade and not story:continue
            if main and not story and cfg.get('occupied'):
                l,r=cfg['occupied']
                free_runs=cut(free_runs,l+x,r+x)
            if cfg.get('no_windows'):continue
            if L<1.141 or p['kind'] in ('shed','temple'):continue
            if not main and not free(f,L/2,.63,k) and not free(f,.76,.63,k):continue
            slots=[(.116,L-.116)] if story else free_runs
            for a,b in slots:
                if b-a<1.032:continue
                n=max(1,round((b-a)/(2.943 if main else 3.754)))
                cell=(b-a)/n
                for j in range(n):
                    u=a+(j+.5)*cell
                    if old and story:
                        u+=sin(story*2.169+k)*min(.279,max(0,(cell-1.755)/2))
                    if not free(f,u,.614,k):continue
                    if chapel:
                        if story%2==0:
                            arch(f.sub(u,.009,.992),min(cell*.69,1.293),min(h-bottom-1.36,4.609),'807062',.113,window=True)
                            trim(f,u-cell/2,.009,1.26,.349,2.572,.339,STONE[1])
                        continue
                    if old and not story and not trade and k%11==1 and main and cell>2.171:
                        infilled_arch(f.sub(u,0))
                        continue
                    w=min(cell-.367,cfg.get('width',1.183 if p['kind']=='school' else .961))
                    shutters=tone if cfg.get('shutters') and cell>w+1.041 else None
                    height_w=cfg.get('wh',.963 if height<2.68 else 1.249)
                    if cfg.get('window'):
                        cfg['window'](f.sub(u,0),w,height_w)
                        continue
                    window(f,u,1.606+cfg.get('lift',0),w,height_w,shutters,cfg['frame'],cfg['style'],
                           main or not story,main and j==0 and story==1 and k%9==2)
    w=info['width']
    if info.get('workshop'):pass
    elif old and w<2.63:arch(layer(front,'Stone'),w,2.448 if trade else 2.293,tone,.132)
    else:site.door(front,w,tone,w>2.64,trade)
    if cfg.get('landing',True):landing(front,w,z,trade)
    if old and min(-info['left'],info['right'])>w/2+.411:
        lamp(front.sub(w/2+.34,.042,2.254),'ffc17e',k%6!=1)
    site.fixtures(k,h+cfg['rise'],base)


def old_town(p,g,levels,z,info,rng):
    k=p['id']
    base,floors,h,total,_=levels[k]
    if k==3520:return ruin_store(p,base,h,total,z,info)
    if p['kind'] in ('tower','lighthouse'):return turret(p,base,h,total)
    if k in (2278,2339):return hall(p,base,h,total,info,rng.choice(TILE))
    if 13351<=k<=13362:
        q=p['parts'][0]
        f=Frame(q['x'],q['y'],base,q['angle'],'Stone')
        f.rod((0,0,-.673),(0,0,h),q['w']/2,'9d9278',n=20,solid=True)
        return site.round_roof(layer(f,'Shrubs'),q['w'],q['d'],h,total,'8c9559')
    wall=rng.choice(STONE)
    sub='Stone' if k%3==1 else 'Walls'
    last='Stone' if k%13==0 else 'Walls'
    upper='a8705a' if k%13==0 else rng.choice(('cdbfa6','d6cab4','c8bda6'))
    cfg=dict(style=OLD,stone=wall,frame='e0d2b6',shutters=k%2,base=.227,
             walls=[('Stone',wall),(sub,'b8aa91'),(last,upper),('Walls',shade(upper,1.079))],
             rise=total-h)
    if p['kind']=='chapel':cfg.update(walls=[('Stone',wall)],shutters=False)
    shared_face(p,g,base,h,floors,z,info,cfg,rng)
    a=p['parts'][0]
    roof=rng.choice(TILE)
    wings=[dict(v,color=shade(roof,1-j*.026))for j,v in enumerate(p['parts'])]
    if p['kind']=='stone' and k%4==1 and a['roof']=='gable' and min(a['w'],a['d'])>5.15:
        wings[0]=dict(wings[0],roof='gable')
        p=dict(p,kind='house')
    site.roofs(dict(p,parts=wings),base,h,total,dict(info,color='79624d',shop=False),
               last,upper,rng)
    if p['kind']=='stone' and k%5:
        q=Frame(a['x'],a['y'],base,a['angle'],'Stone')
        x,y=(a['w']*.154,0)if a['w']>a['d'] else (0,a['d']*.174)
        q.b(x,y,total-.612,.542,.718,1.946,'9b8774')
        q.b(x,y,total+.349,.654,.846,.131,'c1af91')
    if k==2257:
        for edge in edges(g):
            f=along(edge,base+total,'Iron')
            f.b(edge.length/2,0,.53,edge.length,.053,1.06,'b8ac98')
    if p['kind']=='chapel' and k in (83,84):
        f=Frame(a['x'],a['y'],base,a['angle'],'Stone')
        if a['w']>a['d']:f=f.sub(0,0,0,pi/2)
        for s in (-1,1):
            q=f.sub(0,s*max(a['w'],a['d'])/2,h*.735,0 if s>0 else pi)
            q.rod((0,0,0),(0,.117,0),1.833,'c4af8e',n=20)
            layer(q,'Windows').rod((0,.114,0),(0,.145,0),1.557,'6c8998',n=20)
            for j in range(12):
                q.rod((0,.165,0),(1.572*cos(j*pi/6),.165,1.572*sin(j*pi/6)),.073,ASHLAR,n=5)


def build(p,g,levels,z,info,district,benches,chimneys,surfaces):
    k=p['id']
    base,floors,h,total,_=levels[k]
    rng=Random(541*k)
    if p['kind'] in ('canopy','pdeck','greenhouse','kiln','silo') and district not in (SNOW,):
        return site.build(p,g,levels,z)
    if district==OLD:return old_town(p,g,levels,z,info,rng)
    if district in (FOREST,SNOW):
        import _reg_timbers
        return _reg_timbers.build(p,g,levels,z,info,district,benches,chimneys,surfaces,rng)
    import _reg_villages
    return _reg_villages.build(p,g,levels,z,info,district,surfaces,rng)

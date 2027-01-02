"""Small settlement building kit. Roof pitch, eaves and wall finish are local."""
from math import atan2,ceil,cos,pi,sin,tan,tau
from random import Random
from shapely.geometry import Point,Polygon
import shapely as sh
from mesh import Frame,shade
import architecture as site
from architecture import layer,along,edges,quad,trim,free,landing,mix
from _reg_streets import shared_face,window,OAK,IRON,hall

# Ground floor wall height, pitch (degrees), projection, wall material,
# plaster/stone, tile colour, door paint.
RECIPES={
'盐湾':(3.,0,0,'Walls','e9dfc9 e2d5ba efe8d8 dccbab','e9dfc9','5b7f8c 7d8f8a 8a6c4c'),
'石滩':(2.5,20,.5,'Stone','9a9b96 a5a397','6e6250 776b58','5e7f86 8d4c3a e6dfcc'),
'茶坡':(2.7,17,1.1,'Walls','e6d9bd dfd0b0','7b4a38 86543f','5b6b4c 6f4f35 4c5c56'),
'青榄村':(2.8,10,.3,'Stone','d6c6a4 cdbb97 ddd0b3','b98a62 c29872','6c7d5c 8a7a5a 7f9296'),
'海门村':(2.8,23,.2,'Stone','a2614a ab6a51 97584a','5f666b','3f6a5c 8f3f37 3f5f86'),
'西湾村':(2.7,32,.2,'Timber','5b544c 675e53 4f5354','8a4a3a 7f5042','a94f3c d3a54a 5f97a0'),
'长滩村':(2.9,17,.5,'Timber','e3ddcc cfdad6 ead9bd d9dfd0','9aa6a6 a8a199','6f9a9c c98a5c 7f8f6a'),
'盐田村':(3.,20,.3,'Walls','e8cfb0 ecd9c0 e6d6a8 dcc6b4','f2efe6','54756a 6a5a4a 4f6f86'),
'鹭湾村':(2.45,29,.8,'Timber','a9aaa2 b5b2a5 9da19c','a08c66 94866a','5f7f7c 7b6a52 8f9a86'),
'半山驿':(2.7,18,.8,'Stone','a39d90 aba392','7d8384 868a86','6a4a32 4d6152 7d3f32'),
'南灯村':(2.8,19,.3,'Walls','efebe0 f3efe6 e9dfc6','6f93a5 7f9fae','2f5f7f b04a38 3f7565'),
'风草村':(2.25,20,.3,'Stone','a89f8a 9d9582','8fa055 a3a75c','3f6f86 a8563f d3a13f'),
'风沙驿':(2.55,0,0,'Walls','d9bd8c d2b27e e2cba0','d9bd8c','5a4030 3f7f8f 7a5a3a'),
'苔径口':(.5,60,.22,'Timber','6b5744 75604a 5f5142','76904c 86954f','8a5a35 4f6f60 a3532f'),
'椰影岛':(2.4,32,1.,'Timber','cfae72 c19d62 d9bf8a','b3955c a58a58','3f8f8a 8a5a35 d0703f')}
WORK={2011,2028,2172,2181,2309,2186}
WIDE={2115,2175,2176,2177,2178,2329,2331,2005,2180}
WHITE='f3eddc'


def front(i,p,g,district,update):
    recipe=RECIPES[district]
    k=p['id']
    w=3.26 if k in WIDE else 3.65 if k in WORK else i['width']
    update(i,p,g,w,Random(k*407).choice(recipe[-1].split()),k in WORK)
    i['workshop']=k in WORK
    if k in WORK or district=='苔径口':i['bays']=[]
    if district in ('长滩村','椰影岛') and p['kind'] in ('hut','house','shop','hospital'):
        lift=.6 if district=='长滩村' else 1.15
        i.update(f=i['f'].sub(0,0,lift),base=i['base']+lift)


def clear(f,k,x,y,w,d,surfaces):
    area=Polygon([f.at(x+a*w/2,y+b*d/2)[:2]for a,b in ((1,1),(-1,1),(-1,-1),(1,-1))])
    if surfaces is not None and len(surfaces.query(area,predicate='intersects')):return False
    return all(site._owners[j]==k for j in site._footprints.query(area,predicate='intersects'))


def cladding(name):
    def surface(p,edge,f,storey,main,L,height,foot,c,runs,info):
        b=0 if storey else foot
        k=p['id']
        if storey:runs=[(0,L)]
        for a,t in runs:
            if t-a<.04:continue
            if name in ('西湾村','长滩村','鹭湾村','椰影岛') or name=='半山驿' and storey:
                n=ceil((height-b)/.198)
                for j in range(n):
                    h=b+(j+.5)*(height-b)/n
                    quad(f,(a+t)/2,.009,h,t-a,.019,shade(c,.653))
                if name=='椰影岛':
                    n=ceil((t-a)/.195)
                    for j in range(n):
                        x=a+(t-a)*(j+.5)/n
                        quad(f,x,.014,(b+height)/2,.045,height-b,shade(c,1.097))
            if name=='茶坡':
                trim(f,(a+t)/2,0,height-.214,t-a,.476,.039,'593a2a')
                n=ceil((t-a)/.177)
                for j in range(n):
                    quad(f,a+(t-a)*(j+.5)/n,.054,height-.214,.104,.462,'946946')
            if name=='石滩':
                # Shore stones are domed polygon faces with a lighter shoulder.
                rows=max(2,round((height-b)/.443))
                for j in range(rows):
                    n=max(1,round((t-a)/.68)+(j%2))
                    for u in range(n):
                        x=a+(u+.5)*(t-a)/n
                        h=b+(j+.512)*(height-b)/rows
                        r=(t-a)/n*.501
                        scale=.983+.148*sin(3.914*u+2.481*j+k)
                        pts=[(x+r*cos(y*pi/3),.004,h+(height-b)/rows*.528*sin(y*pi/3))for y in range(6)]
                        for y in range(6):
                            f.tri(pts[y-1],pts[y],(x,.057,h),shade(c,scale*(1.025 if y<4 else .946)))
            if name=='南灯村' and not storey and foot<.944:
                tone=info['skirt']
                quad(layer(f,'Paint'),(a+t)/2,.011,.479,t-a,.951,tone)
        if name=='半山驿' and storey:
            trim(f,L/2,0,.08,L+.145,.172,.179,OAK)
        if main and name=='海门村':
            trim(f,-info['left'],0,2.431,info['width']+.44,.146,.197,'e3d3ad')
    return surface


def deep_window(f,w,h):
    trim(f,0,-.01,1.626,w+.285,h+.26,.156,'d9c7a6')
    quad(layer(f,'Windows'),0,.161,1.626,w,h,'566569')
    for x in (-.19,.19):quad(f,x,.204,1.626,.046,h,OAK)
    trim(f,0,.14,1.626-h/2-.042,w+.291,.081,.135,'ecdfc2')


def leadlight(f,w,h):
    palette=('3f8fa8','4f9f7a','d9963a','a8434a')
    trim(f,0,0,1.472,w+.147,h+.149,.069,'755233')
    for i in range(3):
        for j in range(3):
            quad(layer(f,'Windows'),w*(i-1)/3,.073,1.47+(j-1)*h/3,w/3-.025,h/3-.028,palette[(2*i+j)%4])


def lintel(f,w,h):
    window(f,0,1.575,w,h,None,'f0ddbc','海门村',True)
    trim(f,0,0,1.696+h/2,w+.416,.143,.118,'e3d3ad')


def flue(f,x,y,h,tone):
    q=layer(f,'Stone')
    q.b(x,y,h-.322,.726,.649,2.059,tone)
    q.b(x,y,h+.756,.854,.809,.159,shade(tone,1.124))
    q.b(x,y,h+.849,.448,.394,.027,'52433a')


def pitched(p,a,b,h,district,tone,col,info,rng,partial=False):
    k=p['id']
    wall,pitch,over,material,*_=RECIPES[district]
    f=Frame(a['x'],a['y'],b,a['angle'],'Roofs')
    w,d=a['w'],a['d']
    angle=info['f'].a-f.a
    if district in ('西湾村','苔径口'):
        if abs(cos(angle))<.708:f=f.sub(0,0,0,pi/2);w,d=d,w
    elif w>d:f=f.sub(0,0,0,pi/2);w,d=d,w
    if cos(info['f'].a-f.a)<0:f=f.sub(0,0,0,pi)
    W,D=w/2+over,d/2+over
    hip=district in ('长滩村','盐田村','椰影岛')
    reed=district=='鹭湾村'
    turf=district in ('风草村','苔径口')
    if turf:f=layer(f,'Shrubs')
    if reed or district=='椰影岛':f=layer(f,'Straw')
    if district=='长滩村' or k in (2482,2489):f=layer(f,'Iron')
    if k in (2482,2489):tone='656767'
    r=max(.028,D-W) if hip else D-.248*W if reed else D
    t=.345 if reed or turf else .197 if district=='椰影岛' else .144
    slope=tan(pi*pitch/180)
    H=h+w*.5*slope+t
    eave=h-over*slope+t
    if district=='苔径口':H=min(8.06,H);eave=.482 if h<1 else h-.047
    if district=='椰影岛':
        # Set the palm sheets on a raised ring beam so the wide eaves
        # shelter an adult walking the gallery without crossing the glass.
        eave=h-.183+t
        f.b(0,0,h+.25,w,d,.579,'8b6039')
    fascia=WHITE if district=='西湾村' else '5e4b36' if turf else shade(tone,.797)
    def panel(u,v,a,b):
        n=max(4,min(18,round(W/.367)))
        if turf or district=='长滩村':n=1
        for j in range(n):
            l,m=mix(u,a,j/n),mix(v,b,j/n)
            p,q=mix(u,a,(j+1)/n),mix(v,b,(j+1)/n)
            if k==17201 and j==0:
                gaps=(.069,.131,.184,.401,.491,.694,.758,.83,.943)
                for start,stop in zip((0,)+gaps,gaps+(1,)):
                    if start in (.131,.401,.694):continue
                    f.q(mix(l,m,start),mix(l,m,stop),mix(p,q,stop),mix(p,q,start),tone)
                continue
            if k==17222 and j==1:
                f.q(l,mix(l,m,.44),mix(p,q,.44),p,tone)
                f.q(mix(l,m,.68),m,q,mix(p,q,.68),tone)
                continue
            if district=='盐田村':
                ll,mm=(*l[:2],p[2]),(*m[:2],q[2])
                f.q(l,m,mm,ll,shade(tone,.931))
                f.q(ll,mm,q,p,tone)
            else:
                if district!='苔径口':
                    f.q(l,m,q,p,shade(tone,1+.033*cos(j*3.223)))
                    continue
                # Tessellate a continuous low-relief moss mat. The outer
                # vertices stay on the cut fascia and neighbouring ridge.
                rows=ceil(W/.638)
                cols=ceil(D/.411)
                prev=None
                for row in range(rows+1):
                    line=[]
                    for cell in range(cols+1):
                        inside=0<row<rows and 0<cell<cols
                        fraction=(row+rng.uniform(-.284,.284)*inside)/rows
                        u0=(cell+rng.uniform(-.293,.293)*inside)/cols
                        x,y,z=mix(mix(l,p,fraction),mix(m,q,fraction),u0)
                        dz=(.061+.046*sin(cell*1.511+row*.944)+rng.uniform(-.013,.026))*inside
                        line.append((x,y,z+dz))
                    if prev:
                        for i in range(cols):
                            tint=1+.029*cos(i*1.16+row*.985)+rng.uniform(-.019,.019)
                            f.q(prev[i],prev[i+1],line[i+1],line[i],shade(tone,tint),True)
                    prev=line
        f.q(u,v,(*v[:2],eave-t),(*u[:2],eave-t),fascia)
        if k!=17222:layer(f,'Timber').q(*[(*v[:2],v[2]-t)for v in (u,v,b,a)],shade(fascia,.821))
    for s in (-1,1):
        u,v=(s*W,s*D,eave),(s*W,-s*D,eave)
        a1,b1=(0,s*r,H),(0,-s*r,H)
        panel(u,v,a1,b1)
        if hip:
            panel(u,(-s*W,s*D,eave),a1,a1)
            f.rod(u,a1,.058,tone,n=4)
            f.rod(v,b1,.058,tone,n=4)
        else:
            end=f.sub(0,s*d/2,0,0 if s>0 else pi,key=material)
            if reed:
                mid=H-.346*(H-eave)
                x=.346*W
                end.q((-w/2,0,h-.012),(-x,0,mid-.129),(x,0,mid-.129),(w/2,0,h-.012),col)
                f.tri((-x,s*D,mid),(x,s*D,mid),a1,tone)
                f.tri((-x,s*D,mid-t),(x,s*D,mid-t),(*a1[:2],H-t),fascia)
                f.q((-x,s*D,mid),(x,s*D,mid),(x,s*D,mid-.371),(-x,s*D,mid-.371),fascia)
            elif district=='苔径口':
                bottom=h-.111
                end.tri((-w/2,0,bottom),(0,0,H-.125),(w/2,0,bottom),col,True)
                for j in range(1,ceil(w/.235)):
                    x=w*(j/ceil(w/.235)-.5)
                    top=H-.126-(H-.126-bottom)*abs(2*x/w)
                    quad(end,x,.007,(bottom+top)/2,.021,top-bottom,shade(col,.665))
            else:end.tri((-W,0,eave-t-.056),(0,0,H-.064),(W,0,eave-t-.056),col)
            for m in (-1,1):
                start=(m*W,s*D,eave)
                if reed:
                    # Continue the eave plane to meet both cut corners.
                    apex=(m*x,s*D,mid)
                    f.tri(start,apex,a1,tone)
                    f.tri((*start[:2],eave-t),(*apex[:2],mid-t),(*a1[:2],H-t),fascia)
                    f.q(start,apex,(*apex[:2],mid-t),(*start[:2],eave-t),fascia)
                    for j in range(ceil((W-x)/.166)):
                        p0=mix(start,apex,j/ceil((W-x)/.166))
                        f.rod(p0,(p0[0],p0[1]+.034*s,p0[2]-t-.062*sin(j)),.044,shade(tone,.867+.139*sin(j*2.2)),n=4)
                else:f.q(start,a1,(*a1[:2],H-t),(*start[:2],eave-t),fascia)
                if district=='南灯村':
                    end.rod((m*W,0,eave+.071),(0,0,H+.071),.167,WHITE,n=4)
            if district=='西湾村' and w>3.7:
                end.b(0,.413,H-.462,.126,1.234,.135,'74503b')
                end.rod((0,.976,H-.474),(0,.976,H-.938),.018,'bda66e',n=4)
                layer(end,'Iron').rod((0,.917,H-.936),(0,1.024,H-.936),.071,IRON,n=8)
                if H-h>1.602:window(end,0,h+.493,.734,.743,None,WHITE,'西湾村',False)
        if district=='长滩村':
            count=ceil(2*D/.283)
            for j in range(count):
                f.rod((s*W,D*(2*j/count-1),eave),(0,r*(2*j/count-1),H),.022,shade(tone,1.089),n=4)
        if turf:
            for j in range(ceil(2*D/.136)):
                y=-D+j*.136
                f.tri((W*s,y,eave),(W*s,y+.093,eave),(s*(W+.089),y+.045,eave+.131+.068*sin(j)),shade(tone,1+.084*sin(j*1.338)))
    f.rod((0,-r,H),(0,r,H),.084,tone,n=6)
    if district=='石滩':
        for i in range(round(2*r/.692)):
            f.ball(0,-r+.346+i*.692,H+.09,rng.uniform(.146,.238),'99958b',ry=1.307,rz=.694,n=5)
    if not partial and (district=='海门村' or k in (2477,2489,2011,2172)):
        flue(f,w*.091,d*.217,H+.213,'aa614b' if district=='海门村' else '8c8070')
    return H


def olive_roof(a,b,h,info,tone,col):
    f=Frame(a['x'],a['y'],b,a['angle'],'Roofs')
    w,d=a['w']/2,a['d']/2
    if abs(cos(f.a-info['f'].a))<.7:f=f.sub(0,0,0,pi/2);w,d=d,w
    if cos(f.a-info['f'].a)<0:f=f.sub(0,0,0,pi)
    X,Y=w+.3,d+.3
    H=h+.176327*2*Y
    wall=layer(f,'Stone')
    quad(wall,0,-d,(h+H)/2,2*w,H-h,col)
    for s in (-1,1):
        wall.tri((s*w,d,h),(s*w,-d,H),(s*w,-d,h),col)
    n=ceil(2*Y/.394)
    for j in range(n):
        y=Y*(1-2*j/n)
        v=y-2*Y/n
        k=h+(H-h)*j/n
        t=k+(H-h)/n
        f.q((-X,y,k+.146),(X,y,k+.146),(X,v,t+.129),(-X,v,t+.129),tone)
        f.q((-X,y,k),(X,y,k),(X,y,k+.146),(-X,y,k+.146),shade(tone,.839))
    return H+.146


def gallery(i,k,surfaces,style,rng,z=None):
    f=i['f']
    left,right=i['left']+.126,i['right']-.126
    if right-left<1.546:return
    depth=2. if style=='长滩村' else 1.8
    if style=='青榄村':
        # Only the two posts touch the ground. Span a private front path,
        # but keep both supports off the paving and out of the entrance.
        left=max(left,-3.141)
        right=min(right,3.141)
        for side in (-1,1):
            x=left if side<0 else right
            while abs(x)>1.193 and not clear(f,k,x,1.803,.203,.203,surfaces):
                x-=side*.189
            if side<0:left=x
            else:right=x
        if left>-.94 or right<.94:return
        while depth>.572 and not all(clear(f,k,x,depth,.2,.2,surfaces) for x in (left,right)):
            depth-=.226
    else:
        while depth>.572 and not clear(f,k,(left+right)/2,depth/2+.07,right-left,depth,surfaces):
            depth-=.226
    if depth<=.572:return
    width=right-left
    x=(left+right)/2
    if style=='青榄村':
        tone='8d684a'
        for u in (left,right):
            f.b(u,depth,1.237,.13,.132,2.474,tone,True)
            f.b(u,depth/2,2.509,.148,depth+.18,.133,tone)
        f.b(x,depth,2.536,width+.23,.146,.154,tone)
        for j in range(ceil(width/.357)+1):
            u=left+width*j/ceil(width/.357)
            f.b(u,depth/2,2.597,.085,depth+.281,.078,tone)
            q=layer(f,'Shrubs')
            for t in range(5):
                y=rng.uniform(0,depth)
                z=rng.uniform(2.519,2.751)
                q.tri((u-.219,y,z),(u+.161,y-.227,z+.113),(u+.169,y+.283,z+.023),rng.choice(('739346','9dac5a','658549')))
        if width>4.24 and depth>1.07 and not i['shop'] and clear(f,k,left+.8 if -left>right else right-.8,depth*.56,1.16,1.16,surfaces):
            q=f.sub(left+.819 if -left>right else right-.819,depth*.56)
            q.rod((0,0,-.096),(0,0,.731),.084,tone,n=6)
            q.rod((0,0,.711),(0,0,.793),.577,tone,n=12)
        return depth
    f.b(x,depth/2,-.091,width+.204,depth+.127,.177,'977553',True)
    for u in (left,right):
        if style=='椰影岛' and z:
            bottom=min(-.184,z(*f.at(u,depth)[:2])-f.h-.191)
            f.b(u,depth,(2.454+bottom)/2,.139,.146,2.454-bottom,OAK,True)
            f.rod((u,depth,1.836),(u,depth-.583,2.481),.067,OAK,n=4)
        else:f.b(u,depth,1.028,.139,.146,3.061,OAK,True)
        f.b(u,depth/2,.93,.067,depth,.084,OAK)
        for j in range(4):
            f.b(u,(j+.5)*depth/4,.449,.048,.044,.896,OAK)
    for u,v in ((left,-.737),(.737,right)):
        if v-u<.682:continue
        f.b((u+v)/2,depth,.927,v-u,.081,.067,OAK)
        f.b(v,depth,.454,.064,.073,.908,OAK)
        for j in range(ceil((v-u)/.171)):
            f.b(u+j*(v-u)/ceil((v-u)/.171),depth,.462,.04,.04,.924,OAK)
    roof=layer(f,'Iron' if style=='长滩村' else 'Straw')
    roof.q((left-.203,-.034,2.792),(right+.203,-.034,2.792),(right+.203,depth+.222,2.427),(left-.203,depth+.222,2.427),
           '99a8a8' if style=='长滩村' else 'b69054')
    f.b(x,depth,2.41,width+.285,.148,.131,OAK)
    if style=='椰影岛':
        for j in range(ceil(width/.104)):
            u=left+j*width/ceil(width/.104)
            roof.tri((u,depth+.219,2.431),(u+.139,depth+.219,2.431),
                     (u+.076,depth+.249,2.312+rng.uniform(-.058,.068)),rng.choice(('bfa065','ac814b','987849')))
        if not i['shop'] and depth>1.363 and max(-left,right)>2.627:
            x=left+1.024 if -left>right else right-1.024
            q=f.sub(x,.461)
            for j in range(4):
                q.b(0,(j-1.5)*.106,.411,1.461,.101,.066,'b28551')
            for u in (-.549,.549):
                q.b(u,0,.188,.096,.31,.386,'815637')
            b=layer(q,'Props')
            for j in range(6):
                x=(j%3-1)*.256
                y=j//3*.241+.268
                bottom=z(*q.at(x,y)[:2])-q.h if z else -1.317
                if bottom<-.484:b.ball(x,y,bottom+.139,.147,'997249' if j%3 else '818541',ry=1.124,n=5)
    return depth


def salt_roof(p,g,base,h,i,col,surfaces):
    k=p['id']
    f=Frame(h=base,key='Walls')
    f.flat(g,h,col,True)
    landing_edge=None
    for e in sorted(edges(g),key=lambda a:-a.length):
        q=along(e,base)
        w=e.length
        if not landing_edge and w>5.337 and not i['reserved'].get(e) and clear(q,k,w/2,.61,5.102,1.06,surfaces):
            landing_edge=e
            n=ceil(h/.182)
            for j in range(n):
                x=(w-5.076)*.5+(j+.5)*4.117/n
                t=h*(j+1)/n
                q.b(x,.567,t*.5-.069,4.117/n+.003,1.014,t+.138,shade(col,.956+.034*sin(j)),True)
                q.b(x,1.004,t*.5+.216,4.117/n+.003,.164,t+.621,col)
            q.b(w/2+2.079,.558,h/2-.094,.982,1.037,h+.181,col,True)
            q.b(w/2-.467,0,h+.22,w-.921,.176,.441,col,True)
        else:q.b(w/2,0,h+.226,w+.123,.173,.452,col,True)
    if p['kind']=='adobe':
        a=p['parts'][0]
        q=Frame(a['x'],a['y'],base+h,a['angle'],'Timber')
        X=min(1.547,a['w']*.37)
        Y=min(1.12,a['d']*.37)
        for u in (-X,X):
            for v in (-Y,Y):q.b(u,v,1.077,.094,.092,2.154,OAK)
            q.b(u,0,2.119,.117,Y*2+.267,.116,OAK)
        for j in range(12):q.b(0,Y*(j/5.5-1),2.209,X*2+.358,.14,.059,'b88a5c')
        q.b(0,0,.234,1.382,.636,.083,'b58d66')
        for u in (-.518,.518):q.b(u,0,.119,.068,.447,.237,OAK)
    return h+.451


def weathered(p,base,h,info):
    k=p['id']
    f=info['f']
    leaf=layer(f,'Shrubs')
    if k==17222:
        for j in range(9):
            q=leaf.sub(-.613,.093,0,j*1.441)
            q.rod((0,0,0),(0,.147,.917),.017,'735736',n=4)
            for m in range(5):
                q.tri((0,.132,m*.136+.189),(.132,.171,m*.145+.243),(.069,.336,m*.149+.364),'6a913c')
    elif k==17260:
        for j in range(12):
            x=.419+(j%4)*.134
            y=-.124+j//4*.125
            layer(f,'Iron').rod((x,y,.041),(x+.047,y,.373),.057,'935336',n=6)
            layer(f,'Iron').rod((x+.047,y,.348),(x+.047,y,.423),.086,'9f613b',n=6)
    elif k==17145:
        for m in range(12):
            x=1.062+.131*cos(m*2.1)
            layer(f,'Paint').rod((x,.062,m*.047),(x+.062,.106,m*.047+.082),.075,'eee8df',.008,4)
    elif k==17201:
        for j in range(11):f.b(.786+.112*sin(j),.263,.053*j,.552,.419,.052,'737981',rot=j*.718)
        leaf.ball(.826,.296,.633,.067,'877c43',ry=1.713,rz=.667,n=5)
        leaf.rod((.819,.275,.633),(.716,.065,.63),.036,'877c43',.004,n=5)
    elif k==17257:
        for x in (-1.,0,1.):
            f.rod((x,.028,h-.176),(x*1.247,1.276,-.044),.021,'b8a17e',n=4)
            for j in range(3):
                t=.196+j*.117
                leaf.ball(x*(1+.247*t),.026+1.25*t,(h-.176)*(1-t),.064,'efe7cf',n=4)
    elif k==17241:
        a=p['parts'][0]
        q=Frame(a['x'],a['y'],base,a['angle'],'Timber')
        for s in (-1,1):
            for t in (-1,1):q.b(s*1.147,t*.917,1.201,.126,.129,2.83,OAK,True)
        q.rod((0,0,-.22),(.091,0,1.336),.097,'ac8753',.047,7)
        for j in range(8):
            t=q.sub(.091,0,1.323,j*2.399,key='Shrubs')
            t.q((0,0,0),(.116,.403,.398),(.015,.807,.144),(-.102,.412,.337),'84ac45')

def domes(a,base,h,col,k):
    f=Frame(a['x'],a['y'],base,a['angle'],'Walls')
    w,d=a['w'],a['d']
    if w<d:
        f=f.sub(0,0,0,pi/2)
        w,d=d,w
    n=max(1,round(w/d))
    f.b(0,0,h-.057,w+.132,d+.128,.167,col)
    h1=min(w/n,d)*.527
    for j in range(n):
        q=f.sub((j+.5)*w/n-w/2,0)
        site.round_roof(q,w/n,d,h,h+h1,shade(col,1+.034*cos(k+j)))
    return h+h1


def lookout(a,base,total,h):
    f=Frame(a['x'],a['y'],base,a['angle'],'Timber')
    for j in range(4):
        q=f.sub(0,0,0,pi/2*j)
        q.rod((3.22,3.22,-.57),(2.06,2.06,h),.192,'6d4d32',.145,6,True)
        for t in range(5):
            b=(h-3)*t/5
            u=(h-3)*(t+1)/5
            X=3.22-1.16*b/h
            Y=3.22-1.16*u/h
            q.rod((-X,X,b),(Y,Y,u),.069,OAK,n=4)
            q.b(0,Y,u,2*Y,.164,.194,OAK)
        q.b(0,2.162,h-2.,4.45,.104,1.11,'936d43')
        quad(layer(q,'Windows'),0,2.156,h-.788,4.056,1.202,'738b90')
        layer(q,'Roofs').tri((-2.837,2.837,h),(2.837,2.837,h),(0,0,total),'626768')


def palm_school(a,base,h,total):
    f=Frame(a['x'],a['y'],base,a['angle'],'Timber')
    r=a['w']/2
    f.rod((0,0,-.165),(0,0,.026),r,'b47846',n=24,solid=True)
    layer(f,'Straw').rod((0,0,h),(0,0,total),r+1,'b0965c',.124,n=32)
    for i in range(14):
        q=f.sub(0,0,0,i*tau/14)
        q.rod((0,r-.27,-.44),(0,r-.27,h),.128,OAK,n=7,solid=True)
        q.rod((0,r+.984,h),(0,0,total-.072),.089,OAK,n=5)
        q.b(0,r*.603,.433,1.24,.39,.096,'af8355')
        for t in (-.485,.485):q.b(t,r*.603,.222,.127,.266,.443,OAK)


def pitched_portal(f,w,color,wide):
    # A small projecting roof encloses an off-centre doorway that would
    # otherwise project beyond a sloping gable, or cut through the eave.
    h=2.999 if wide else 2.469
    q=layer(f,'Timber')
    q.b(0,-.598,h/2,w+.241,1.849,h,'644933',True)
    roof=layer(f,'Shrubs')
    roof.b(0,-.56,h+.096,w+.514,2.052,.191,'7d944d')
    site.door(q.sub(0,.33),w,color,wide)


def steep(p,info,base,col,tone,z,rng):
    front=info['f']
    for j,a in enumerate(p['parts']):
        H=pitched(p,a,base,.5,'苔径口',tone,col,info,rng,j>0)
        f=Frame(a['x'],a['y'],base,a['angle'],'Timber')
        w,d=a['w'],a['d']
        if abs(cos(front.a-f.a))<.708:
            w,d=d,w
            f=f.sub(0,0,0,pi/2)
        if cos(front.a-f.a)<0:f=f.sub(0,0,0,pi)
        f.b(0,0,-.144,w,d,1.129,col,True)
        if j:
            if H>4.045 and d>2.88 and w>5.1:
                window(f.sub(0,d/2),0,2.99,1.26,1.205,None,'d9c49f','苔径口',True)
            continue
        centre=(f.x-front.x)*front.c+(f.y-front.y)*front.s
        safe=w/2*(H-2.413)/(H-.517)-.146
        if abs(centre)+info['width']/2>safe:
            pitched_portal(front,info['width'],info['color'],False)
        else:site.door(front.sub(0,.106),info['width'],info['color'])
        # Mask the two side windows to the triangular part of the facade.
        for l,r in ((max(centre-safe,info['left']+.165),-.918),(.918,min(centre+safe,info['right']-.165))):
            if r-l>.764:
                window(front.sub(0,.109),(l+r)/2,1.375,min(1.774,r-l),1.384,None,'ddc8a6','苔径口',True)
        if H>5:
            window(f.sub(0,d/2),0,3.557,1.18,1.352,None,'dabf92','苔径口',True)
        landing(front,info['width'],z)
    for edge,entries in info['reserved'].items():
        for l,r,aux in entries:
            if not aux:continue
            tag,u,w=aux
            q=along(edge,base,'Timber').sub(u,0)
            pitched_portal(q,w,info['color'],tag=='gdoor')
            if tag=='bstep':landing(q,w,z,back=True)


def factory(p,f,h,k):
    if k==2364:
        q=layer(f,'Timber')
        for u in (-16.862,-7.759,7.759,16.862):
            q.b(u,.09,2.649,.152,.198,5.303,'ecdaba')
        q.b(0,.076,2.902,34.095,.175,.131,'e0ccaa')
        q.b(0,.561,2.571,4.498,1.322,.153,'645344')
        for u in (-2.058,2.058):
            q.b(u,1.061,1.164,.181,.166,2.696,'6d5541',True)
            q.rod((u,1.061,1.751),(u*.638,1.061,2.471),.061,'967558',n=4)
        q.rod((0,1.073,2.403),(0,1.073,2.497),.112,'cc9a52',.051,n=9)
    if k==2490:
        iron=layer(f,'Iron')
        x=2.516
        for u in (-.493,.493):
            iron.rod((x+u,0,1.24),(x+u,1.58,.671),.079,'536f73',n=5)
        iron.q((x-.484,0,1.194),(x+.484,0,1.194),(x+.484,1.585,.617),(x-.484,1.585,.617),'82a19b')
    if k==2474:
        for i in range(4):
            q=f.sub((i-1.5)*3.121,-1.72,key='Stone')
            q.rod((0,0,h-7.323),(0,0,h+1.591),.683,'af6848',.406,n=12)
            u=(i-1.5)*3.121
            q.rod((0,0,h+1.482),(0,0,h+1.636),.482,'974936',n=12)
            q.rod((0,0,h+1.632),(0,0,h+1.642),.356,'452e2a',n=12)
            trim(f,u,.023,1.447,1.666,1.172,.125,'945036')
            for j in range(4):
                for l in range(2):
                    quad(layer(f,'Windows'),u+(j-1.5)*.364,.155,1.447+(l-.5)*.48,.319,.449,'ffb75a' if not l else 'db733e')
    if k==2469:
        f.b(1.577,.212,1.528,1.413,.079,.078,OAK)
        for j in range(3):
            q=f.sub(1.119+.431*j,.297,key='Iron')
            q.rod((0,0,.926),(0,0,1.34),.139,'bc6344',.192,9)
            q.rod((0,0,1.345),(0,0,1.356),.166,'493b31',n=9)
            for s in (-1,1):q.rod((s*.184,0,1.293),(0,0,1.564),.018,IRON,n=5)
    if k==2003:
        q=f.sub(-.23,-5.48,h-.049,key='Iron')
        q.rod((0,0,0),(0,0,2.63),.031,IRON,n=5)
        q.rod((-.623,0,2.572),(.677,0,2.572),.016,IRON,n=5)
        q.tri((.486,0,2.675),(.794,0,2.572),(.486,0,2.476),'ab5235')
        q.q((-.642,0,2.708),(-.394,0,2.641),(-.394,0,2.507),(-.642,0,2.432),'ab5235')
        for j in range(3):
            t=q.sub(0,0,2.382,j*tau/3)
            t.rod((0,0,0),(.356,0,0),.018,IRON,n=4)
            t.rod((.356,0,0),(.356,.076,0),.052,'bc8854',.112,n=6)


def build(p,g,levels,z,info,district,surfaces,rng):
    k=p['id']
    a=p['parts'][0]
    kind=p['kind']
    low,n,_,total,_=levels[k]
    base=info['base']
    height,pitch,over,material,colors,tiles,doors=RECIPES[district]
    col=rng.choice(colors.split())
    tone=rng.choice(tiles.split()) if tiles else col
    h=height+3*(n-1)
    if k==17260:
        # Bare frame, visible bolt heads on the floor beyond the missing glass.
        q=info['f']
        for e in edges(g):
            v=along(e,base,'Timber')
            if e==info['edge']:
                w=e.length
                if w>1.396:
                    for s in (-1,1):v.b(w*.5+s*(w*.25+.312),0,1.272,w*.5-.624,.115,2.548,'865c42',True)
                    for t in (.578,1.927):v.b(w*.5,0,t,1.382,.123,.096,'b6966c')
                    v.b(w*.5,0,.207,1.289,.095,.662,'865c42')
                    v.b(w*.5,0,2.285,1.289,.114,.652,'865c42')
            else:v.b(e.length/2,0,1.14,e.length,.153,2.958,'795743',True)
        for i in range(13):
            x=((i%4)-1.5)*.221
            y=-.524-i//4*.212
            m=layer(q,'Iron')
            m.rod((x,y,.04),(x+.111,y,.808),.057,'965538',n=7)
            m.rod((x+.111,y,.808),(x+.134,y,.912),.103,'bb754b',n=6)
        pitched(p,a,base,2.551,district,tone,col,info,rng)
        return
    if k==13457:return lookout(a,base,total,levels[k][2])
    if k==2254:return palm_school(a,base,3,total)
    if k==17241:return weathered(p,base,h,info)
    if kind=='glasshouse':return site.build(dict(p,kind='greenhouse'),g,levels,z)
    if k in (2168,2169):
        hall(p,base,levels[k][2],total,info,tone)
        if k==2169:
            q=Frame(a['x'],a['y'],base,a['angle'],'Timber')
            for j in range(4):
                y=(j-1.5)*1.56
                for i in range(13):
                    x=(i-6)*.496
                    q.rod((x,y-.428,-.108),(x,y+.305,.813),.142,'614635',n=7)
                    for t in range(3):
                        layer(q,'Props').rod((x,y-.262+t*.172,.275+.193*t),
                            (x,y-.262+t*.172,.329+.193*t),.114,'c59a62',.046,n=6)
        return
    if district=='苔径口' and kind not in ('shed',):
        return steep(p,info,base,col,tone,z,rng)
    if district=='苔径口':
        h=2.362
    if k==2116:return repair_dock(p,info,base,levels[k][2],z,rng)
    if k in (2117,2168,2038,2180,2491):
        return hall(p,base,levels[k][2],total,info,tone)
    if k in (2329,2005,2011,2028,2030,2027,2026,2031,2000,2019,2029,2365):h=max(h,height+3)
    if kind in ('ware','factory','barn'):h=max(h,levels[k][2])
    if k==2489:h=4.643
    foot=.39
    stone='aaa392'
    frame='e9e0d1'
    if district=='南灯村':
        foot=.95
        stone='2f5f7f' if k%5 else ('b04a38','d79b3a','3f7565')[k%3]
        info['skirt']=stone
    if district in ('茶坡','青榄村'):frame='66472f'
    if district=='盐湾' and k%13==3:col='d5b47d'
    cfg=dict(style=district,stone=stone,walls=[(material,col)],frame=frame,
             base=foot,surface=cladding(district),rise=total-h)
    if district in ('长滩村','风草村','风沙驿'):
        mounts=[(o,pt) for o,pt in site._fixtures.get(k,()) if o['kind'] in ('roofsun','roofgarden')]
        if mounts:
            cfg['rise']=rack(p,mounts,base,h,pitch)
    if district=='半山驿':cfg['walls'].append(('Timber','956444'))
    if district in ('盐田村','青榄村'):
        cfg['shutters']=True
    if district=='南灯村':cfg.update(skirt='Paint')
    if district=='盐湾':cfg.update(window=deep_window,width=.648,wh=.789)
    if district=='海门村':cfg['window']=lintel
    if district=='风草村':cfg.update(width=.719,wh=.87,lift=-.173)
    if district=='风沙驿':cfg.update(window=leadlight,width=.741,wh=.812)
    if k==2006:cfg.update(width=1.883,wh=1.916,window=sail_window)
    if district=='鹭湾村':cfg.update(width=.864,wh=.811,lift=-.197)
    if k==2364:cfg.update(width=1.85,wh=1.154,lift=-.224)
    if k==2030:cfg.update(width=2.315,wh=.449)
    if k==2186:cfg.update(width=1.678,wh=1.747)
    if district=='椰影岛':cfg.update(lift=-.247,wh=.924)
    if k in (17260,2490):cfg.update(no_windows=True)
    if k==2474:cfg.update(occupied=(-6.066,6.066))
    if base>low:
        cfg.update(stilts=True,landing=False)
        Frame(h=base,key='Timber').flat(g,0,'967350',True)
    if k in (17222,17260,17201,17145,17257):weathered(p,base,h,info)
    shared_face(p,g,base,h,n,z,info,cfg,rng)
    if district=='盐湾':salt_roof(p,g,base,h,info,col,surfaces)
    else:
        for j,part in enumerate(p['parts']):
            if district=='青榄村':peak=olive_roof(part,base,h,info,tone,col)
            elif district=='风沙驿':peak=domes(part,base,h,col,k)
            else:peak=pitched(p,part,base,h,district,tone,col,info,rng,j>0)
            if not j:total=peak
    f=info['f']
    if district=='青榄村' and kind=='adobe' or base>low:
        depth=gallery(info,k,surfaces,district,rng,z)
        if depth:
            import reg_homes
            reg_homes.galleries[k]=depth
        if base>low:
            q=f.sub(0,depth or 0)
            if k==2365:clinic_ramp(q,z)
            else:landing(q,info['width'],z)
    if district=='盐田村' and kind=='house':
        from _reg_tropic import water_jar
        s=1 if info['right']>-info['left'] else -1
        q=f.sub(s*(max(info['right'],-info['left'])-.651),.432)
        ground=z(q.x,q.y)-base
        water_jar(q.sub(0,0,ground-.019),rng)
        q.rod((0,-.18,ground+.918),(0,-.18,h+.018),.041,WHITE,n=7)
        q.rod((0,-.18,ground+.918),(0,0,ground+.862),.041,WHITE,n=7)
    if district=='半山驿' and n>1:
        from _reg_timbers import gallery as balcony
        balcony(p,info,h,'98633e',rng,surfaces)
    factory(p,f,total,k)

def sail_window(f,w,h):
    # Cream and ochre folds just behind tall, white-painted mullions.
    trim(f,0,0,1.553,w+.174,h+.184,.079,WHITE)
    quad(layer(f,'Windows'),0,.081,1.553,w,h,'526769')
    for j in range(7):
        x=w*(j-3)/8
        b=1.553-h*(.172+j*.041)
        t=1.553+h*.424
        quad(layer(f,'Paint'),x,.093,(b+t)/2,w/8+.004,t-b,'dcc79a' if j%2 else 'b4a582')
    trim(f,0,.088,1.56,.077,h,.045,WHITE)
    trim(f,0,.094,1.884,w,.079,.045,WHITE)


def repair_dock(p,info,base,h,z,rng):
    a=p['parts'][0]
    f=Frame(a['x'],a['y'],base,a['angle'],'Timber')
    w,d=a['w'],a['d']
    h=max(h,3.782)
    pitched(p,a,base,h,'西湾村','864737','51463b',info,rng)
    # The long seaward elevation is open. The original service door is
    # retained in the east gable, independently of the boat entrance.
    f.b(0,0,-.183,w,d,.338,'8d765a',True)
    for t in (-1,1):
        q=f.sub(t*w/2,0,0,-t*pi/2)
        q.b(0,0,h*.5-.213,d,.168,h+.426,'52493e',True)
        for j in range(ceil(d/.276)):
            quad(q,(j+.5)*d/ceil(d/.276)-d/2,.087,h*.5,.028,h,'332e2b')
        f.b(0,t*d/2,h-.135,w,.273,.262,'422e23')
    f.b(0,-d/2,h*.5-.144,w,.191,h+.288,'54463a',True)
    for x in (-10.843,-8.12,8.12,10.843):
        f.b(x,0,h-.193,.187,d,.216,OAK)
        for s in (-1,1):
            f.b(x,s*(d/2-.106),h/2,.239,.226,h,'674735',True)
            f.rod((x,s*6.842,h-1.271),(x,s*5.183,h-.133),.097,OAK,n=4)
    site.door(info['f'].sub(0,.093),info['width'],info['color'])
    landing(info['f'],info['width'],z)
    # A fishing boat on stocks, with an open patch of missing planking.
    q=f.sub(0,2.09)
    for x in (-3.,0,3.):
        q.b(x,0,.162,.262,3.837,.324,'68432c',True)
        for s in (-1,1):
            q.rod((x,s*1.658,.186),(x,s*1.108,.918),.107,OAK,n=4)
    def hull(j,t,s):
        u=j/8-1
        return 5.8*u+.312*t*u,s*(.083+sin(.5*pi*t)*1.774)*(1-u*u),.324+1.673*t+.451*u*u
    for s in (-1,1):
        for j in range(16):
            for r in range(7):
                if s>0 and 4<=j<8 and 2<=r<=4:continue
                u,v=r/7,(r+1)/7
                colour=('5b5145','4e453b','874936','537972','5d857d','d6c7a2','527976')[r]
                q.q(hull(j,u,s),hull(j+1,u,s),hull(j+1,v,s),hull(j,v,s),colour,True)
            q.rod(hull(j,1,s),hull(j+1,1,s),.071,'c5965d',n=5)
            if j>0:
                for r in range(4):
                    q.rod(hull(j,r/4,s*.938),hull(j,(r+1)/4,s*.938),.061,'bd8151',n=4)
    for j in range(8):
        f.b(-5.176,-5.45,.126+j*.171,6.759-j*.172,.312,.159,shade('bd8e56',.869+.129*sin(j)),True)

def clinic_ramp(f,z):
    q=layer(f,'Stone')
    length=4.28
    drop=z(*q.at(0,length)[:2])-q.h
    q.q((-1,0,0),(1,0,0),(1,length,drop),(-1,length,drop),'e2d9bd',True)
    for s in (-1,1):
        q.q((s,0,0),(s,length,drop),(s,length,drop-.23),(s,0,drop-.23),'c6baa3')
        r=layer(q,'Iron')
        x=.953*s
        for j in range(5):
            y=length*j*.25
            t=drop*j*.25
            r.rod((x,y,t),(x,y,t+.821),.042,'658384',n=6)
        r.rod((x,0,.821),(x,length,.821+drop),.048,'719899',n=6)


def rack(p,mounts,base,h,pitch):
    # Keep the mapped array centres and angles. Leg lengths vary across
    # pitched roofs and over the shoulders of the adobe domes.
    rise=max(min(a['w'],a['d'])*(.527 if not pitch else tan(pitch*pi/180)/2)
             for a in p['parts'])+(.479 if pitch==20 else .239)
    for o,pt in mounts:
        q=Frame(pt.x,pt.y,base+h,o['angle'],'Timber')
        garden=o['kind']=='roofgarden'
        X,Y=(3.09,1.859) if garden else (1.967,.832)
        for s in (-1,1):
            q.b(s*X,0,rise-.042,.119,Y*2+.093,.116,OAK)
            for t in (-1,1):
                q.b(s*X,t*Y,rise/2,.088,.094,rise,OAK)
            q.b(0,s*Y,rise-.087,2*X+.117,.13,.104,OAK)
    return rise

"""Flat-colour planted rows, vineyard trellises and meadow patches."""
from math import ceil, cos, sin
import shapely as sh
from random import Random

from coast_yards import _grass, _allotment
from mesh import Frame, shade
from yards import _tuft


def _vines(poly,z,rng):
    from reg_yards import _field_rows
    n = 0
    color = rng.choice(('718943','799745','698942','859a42'))
    for f,length in _field_rows(poly.buffer(-.57),2.26):
        spans = max(1,ceil(length/4.71))
        prev = None
        for j in range(spans+1):
            x = length*j/spans
            g = z(*f.at(x,0)[:2])
            # Exposed trellis below the foliage. Divide the canopy into four lit planes.
            w = rng.uniform(.32,.42)
            h = rng.uniform(1.24,1.49)
            section = [(x,-w*.56,g+.43),(x,-w,g+h*.84),(x,0,g+h),
                       (x,w,g+h*.81),(x,w*.56,g+.43)]
            f.q((x-.048,0,g-.16),(x+.048,0,g-.16),(x+.045,0,g+h+.084),
                (x-.045,0,g+h+.084),'896644')
            f.q((x,-.046,g-.16),(x,.046,g-.16),(x,.046,g+h+.084),
                (x,-.046,g+h+.084),'755439')
            if prev:
                for i,s in enumerate((.77,1.,1.1,.85)):
                    f.q(prev[i],section[i],section[i+1],prev[i+1],shade(color,s*rng.uniform(.94,1.05)))
                if rng.random()<.39:
                    a = .5*(prev[0][0]+x)
                    b = .5*(prev[0][2]+section[0][2])
                    side = rng.choice((-1,1))
                    f.tri((a-.108,side*w*.715,b+.205),(a+.135,side*w*.715,b+.207),
                          (a,side*w*.759,b-.031),'6c536b')
                n += 1
            prev = section
    return n


def _furrows(poly,k,z,rng):
    from reg_yards import _field_rows
    wheat = k=='wheat'
    bean = k=='bean'
    h = .92 if wheat else .58 if bean else .415
    color = rng.choice(('dbb759','e6c16c','ccac4a') if wheat else
                       ('558048','7d9f4b','649143','588348') if bean else
                       ('759445','83a455','639044','598b50'))
    spacing = 1.22 if wheat else 1.49
    n = 0
    for line,length in _field_rows(poly.buffer(-.65),spacing):
        count = max(1,ceil(length/4.86))
        prev = None
        c = shade(color,rng.uniform(.954,1.055))
        for j in range(count+1):
            x = j*length/count
            g = z(*line.at(x,0)[:2])
            height = h*rng.uniform(.83,1.13)
            row = [(x,-.584,g-.13),(x,-.352,g+height*.97),
                   (x,.181,g+height),(x,.561,g-.106)]
            if prev:
                for b,s in enumerate((.751,1.082,.89)):
                    line.q(prev[b],row[b],row[b+1],prev[b+1],shade(c,s))
                if j%2 or wheat:
                    line.tri(prev[1],row[1],(x-.084,-.436,g+height+.145),shade(c,1.125))
                n += 1
            prev = row
    return n


def _patches(D,poly,k,z,rng):
    from reg_yards import _blossom
    moss = k in ('moss','mossbed')
    reed = k=='reedbed'
    flowers = k=='flower'
    herb = k=='herb'
    windy = D.name=='风草村'
    pitch = .472 if herb or flowers else .959 if moss or reed else 1.62 if windy else 2.074
    safe = poly.buffer(-.23 if herb else -.392)
    if safe.is_empty:
        return 0
    a,b,c,d = safe.bounds
    sh.prepare(safe)
    n = 0
    petal = rng.choice(('f2b748','fff2cf','da655a','ad99dc'))
    for i in range(ceil((c-a)/pitch)):
        for j in range(ceil((d-b)/pitch)):
            x,y = a+(i+rng.uniform(.09,.917))*pitch,b+(j+rng.uniform(.04,.931))*pitch
            if not sh.contains_xy(safe,x,y):
                continue
            if not (flowers or herb) and sin(x*.21)+cos(y*.44)<-1.27:
                continue
            t = .49+rng.uniform(-.184,.184) if windy else rng.random()*6.283
            f = Frame(x,y,z(x,y),t,'Vegetation')
            green = rng.choice(('668742','7da54d','4e824b','59884e'))
            if moss:
                _tuft(f,0,0,-.051,.362,.174,green,rng)
            elif herb or flowers:
                _tuft(f,0,0,-.042,.242,.39,green,rng,petal if flowers or n%6==1 else None)
            elif reed:
                _grass(f,rng.uniform(.995,1.673),.319,green,rng,n%5==1)
            else:
                h = rng.uniform(.454,.814) if windy else rng.uniform(.269,.556)
                _grass(f,h,.354,'93a74b' if windy else green,rng)
                if k=='meadow' and rng.random()<.366:
                    _blossom(f,(0,0,.76*h),.109,petal if i%3 else 'fff0cd',0)
            n += 1
    return n


def field(D,poly,k,z,rng):
    if k=='vine':
        return _vines(poly,z,rng)
    if k=='vegbed':
        return _allotment(poly,z,rng,rng.randint(0,3))[1]
    if k in ('wheat','bean','veg'):
        return _furrows(poly,k,z,rng)
    if k=='teab':
        # The exact clipped tea contours are in the line layer. Do not plant twice.
        return 0
    return _patches(D,poly,k,z,rng)


def monastery(D,z):
    import json
    from reg_yards import _blossom
    survey = json.loads((D/'地图'/'街上的造型.json').read_bytes())['东西']
    rng = Random(740014)
    planted = 0
    for item in survey:
        if item['街']!='修道院':
            continue
        shape = sh.Polygon(item['边'])
        x,y = shape.centroid.coords[0]
        if item['名字']=='老井':
            _well(x,y,z,item,rng)
            continue
        if item['名字']!='药草畦':
            continue
        (a,b),(c,d) = item['边'][:2]
        from math import atan2,dist
        f = Frame(x,y,0,atan2(d-b,c-a),'Stone')
        u,v = dist((a,b),(c,d))*.5,dist(*item['边'][1:3])*.5
        def bed(X,Y):
            return z(*f.at(X,Y)[:2])
        for direction in (-1,1):
            for along in (True,False):
                length = u if along else v-.165
                n = ceil(2*length/.52)
                for i in range(n):
                    t = length*((i+.5)*2/n-1)
                    X,Y = (t,direction*(v-.082)) if along else (direction*(u-.082),t)
                    w,h = 2*length/n-.011,.162
                    tone = rng.choice(('b5aa95','aa9b83','bdb19a','b0a38c'))
                    f.b(X,Y,bed(X,Y)+.039,w if along else h,h if along else w,.374,tone)
        f.q(*[(X,Y,bed(X,Y)+.153) for X,Y in ((-u+.105,-v+.105),(u-.105,-v+.105),
                                                (u-.105,v-.105),(-u+.105,v-.105))],'715239')
        kind = planted%4
        green = ('7f9a5c','648861','809f50','98a865')[kind]
        leaves = f.sub(0,0,key='Shrubs')
        for i in range(5):
            for j in range(7):
                X,Y = (i-2)*.413,(j-3)*.418
                g = bed(X,Y)+.13
                h = rng.uniform(.274,.362)
                _tuft(leaves,X,Y,g,.246,h,green,rng)
                if kind==1:
                    for dx in (-.061,.061):
                        leaves.rod((X,Y,g+.131),(X+dx,Y,g+.35),.013,'708448',n=4)
                        leaves.rod((X+dx,Y,g+.311),(X+dx*1.2,Y,g+.389),.028,'9582aa',.018,n=4)
                elif kind!=3 and (i+j)%3==0:
                    _blossom(leaves,(X,Y,g+h*.9),.079,'ede7c7' if not kind else 'f3bf58',.27)
        planted += 1
    return planted


def _well(x,y,z,item,rng):
    from math import tau
    f = Frame(x,y,z(x,y),.12,'Stone')
    f.rod((0,0,-.171),(0,0,.224),.878,'486470',n=20)
    # Offset the joints in each course. The inside stays visible from an upper window.
    for j in range(4):
        n = 11 if j==3 else 14
        r = 1.096 if j==3 else 1.027
        for k in range(n):
            angle = tau*(k+.5*(j%2))/n
            a,b = angle+.007,angle+tau/n-.007
            bottom = .213*j if j else -.26
            top = .213*(j+1)+rng.uniform(-.004,.004)
            def p(t,d,h):
                return cos(t)*d,sin(t)*d,h
            c = shade(item['颜色'],rng.uniform(.998,1.238))
            f.q(p(a,r,bottom),p(b,r,bottom),p(b,r,top),p(a,r,top),c)
            f.q(p(a,.731,bottom),p(b,.731,bottom),p(b,.731,top),p(a,.731,top),shade(c,.68))
            if j==3:
                f.q(p(a,r,top),p(b,r,top),p(b,.731,top),p(a,.731,top),shade(c,1.109))
                f.q(p(a,r,bottom),p(a,r,top),p(a,.731,top),p(a,.731,bottom),shade(c,.82))
    oak = f.sub(0,0,key='Timber')
    iron = f.sub(0,0,key='Iron')
    for sign in (-1,1):
        oak.b(.923*sign,0,1.668,.164,.167,1.713,'785236')
        iron.b(.923*sign,0,1.044,.183,.19,.08,'535451')
        oak.rod((.921*sign,0,2.128),(.624*sign,0,2.507),.064,'89603e',n=5)
    oak.b(0,0,item['顶']-.077,2.312,.211,.154,'815934')
    oak.rod((-1.155,0,1.897),(1.063,0,1.897),.093,'97704f',n=10)
    for i in range(9):
        u = (i-4.5)*.047
        oak.rod((u,0,1.897),(u+.045,0,1.897),.13,'d2af79',n=8)
    oak.rod((-.193,-.124,1.895),(-.193,-.124,.214),.023,'b59465',n=5)
    iron.b(-1.121,0,1.706,.072,.089,.399,'484443')
    oak.rod((-1.12,0,1.529),(-1.344,0,1.529),.05,'a57a53',n=7)
    oak.rod((0,.892,.848),(0,.892,1.168),.133,'996845',.174,n=9)
    iron.rod((0,.892,1.154),(0,.892,1.186),.177,'4d5050',n=9)
    for side in (-1,1):
        iron.rod((side*.168,.892,1.12),(0,.892,1.321),.012,'555049',n=4)

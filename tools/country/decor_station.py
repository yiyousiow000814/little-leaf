"""Bake the Station Street repairs. Run from repository root (NumPy).
Local metres, Y up, front toward +Z. No survey edits or node translations.
"""
from pathlib import Path
import json
import zlib
import struct
import numpy as np
from math import sin, cos, pi, tau

FABRIC, WOOD, METAL, GLAZE, FIRE = range(5)
brass, iron = 'd59a51', '423936'
xyz, normals, paint, triangles = [], [], [], []
up = np.array([0., 1., 0.])


def unit(v):
    return v / np.maximum(1e-9, np.linalg.norm(v, axis=-1, keepdims=True))


def shell(rows, color, material=FABRIC, cap=True):
    # Rings progress upward. A round section starts on +X and turns toward +Z.
    rings = np.asarray(rows)
    m, n = rings.shape[:2]
    a = np.arange(n)
    k = a + len(xyz)
    idx = np.arange(m - 1)[:, None] * n + k
    nxt = np.arange(m - 1)[:, None] * n + np.roll(k, -1)
    tangent = unit(np.roll(rings, -1, 1)-rings) + unit(rings-np.roll(rings, 1, 1))
    dy = unit(np.diff(rings, axis=0))
    rise = np.concatenate([dy[:1], dy[1:] + dy[:-1], dy[-1:]])
    normals.extend(unit(np.cross(rise, tangent)).reshape(-1, 3))
    xyz.extend(rings.reshape(-1, 3))
    rgba = [*bytes.fromhex(color), material]
    paint.extend([rgba] * (m*n))
    triangles.extend(np.stack([idx, nxt, idx+n, nxt, nxt+n, idx+n], -1).reshape(-1, 3))
    if not cap:
        return
    for end, sign in [(0, -1), (-1, 1)]:
        normal = unit(np.mean(rise[end], axis=0)) * sign
        start = len(xyz)
        xyz.extend(rings[end])
        xyz.append(rings[end].mean(0))
        normals.extend([normal]*(n+1))
        paint.extend([rgba]*(n+1))
        for j in range(n):
            triangles.append((start+n, start+j, start+(j+sign) % n))


def pipe(path, radii, color, material=METAL, sides=12):
    path = np.asarray(path)
    tangents = unit(np.gradient(path, axis=0))
    x = np.eye(3)[np.argmin(abs(tangents[0]))]
    rings = []
    for p, y, r in zip(path, tangents, np.broadcast_to(radii, (len(path),))):
        z = unit(np.cross(x, y))
        x = np.cross(y, z)
        rings.append([p+r*(cos(t)*x+sin(t)*z) for t in np.arange(sides)*tau/sides])
    shell(rings, color, material)


def box(pos, size, color, radius=.008, mat=WOOD):
    half = np.array(size)*.5
    r = min(radius, min(half)*.94)
    rings = []
    # Corners are filleted on all twelve edges. Keep a flat run on the top.
    for sign in [-1, 1]:
        for t in ([1.48, .77, 0] if sign == -1 else [0, .77, 1.48]):
            y = sign*(half[1]-r+r*sin(t))
            pts = []
            for j, (x,z) in enumerate([(1,1),(-1,1),(-1,-1),(1,-1)]):
                for a in np.linspace(0., pi*.5, 3)+j*pi*.5:
                    pts.append([x*(half[0]-r)+r*cos(t)*cos(a), y,
                                z*(half[2]-r)+r*cos(t)*sin(a)])
            rings.append(np.array(pts)+pos)
    shell(rings, color, mat)


def coats():
    # Pattern colours are supplied by the A/B/C variant shader.
    box((0,1.65,-.135),(.9,.1,.03),'925538')
    for x in (-.418,.418):
        pipe([(x,1.65,-.121),(x,1.65,-.114)],.008,brass)
    # A short jacket, a toggle coat and a longer belted coat. Fold lines
    # start at the shoulder seams, not painted vertically down the centre.
    for i, (x, hem, tilt) in enumerate([(-.257,.86,-.023),(.016,.74,.014),(.29,.775,.012)]):
        col = ['ff0000','00ff00','0000ff'][i]
        def cloth(profile, seam=False):
            rings = []
            for y, rx, rz, zc in profile:
                f = (1.52-y)/(1.52-hem)
                pts = []
                for a in np.arange(48)*tau/48:
                    wave = sin(a*7+i+f*.65)+.43*sin(a*11-f*1.4)
                    q = wave*(.045+.089*f)
                    pts.append((x+tilt*f+rx*cos(a)*(1.+.3*q), y+.007*f**3*wave,
                                zc+rz*sin(a)*(1.+q)))
                rings.append(pts)
            shell(rings,col,cap=not seam)
        cloth([(hem,.135,.067,-.017),(hem+.01,.142,.071,-.017),
               (hem+.065,.139,.066,-.017),(1.025,.128,.065,-.019),
               (1.133,.12,.06,-.019),(1.18,.117,.059,-.016),
               (1.24,.119,.062,-.02),(1.37,.128,.066,-.018),
               (1.443,.129,.063,-.02),(1.485,.109,.057,-.023),
               (1.526,.062,.042,-.023),(1.55,.049,.035,-.028)])
        cloth([(1.493,.075,.058,-.021),(1.521,.081,.06,-.021),
               (1.569,.073,.05,-.028),(1.575,.056,.035,-.029),
               (1.549,.047,.029,-.028)], True)
        # Forged hook attached to the board and passing through a fabric loop.
        pipe([(x,1.65,-.123),(x,1.65,-.081),(x,1.647,-.043),(x,1.668,-.026)],
             [.013,.008,.009,.012], brass)
        pipe([(x-.027,1.54,-.037),(x-.017,1.64,-.055),(x,1.665,-.055),
              (x+.017,1.64,-.055),(x+.027,1.54,-.037)],.007,'926040',FABRIC)
        for s in [-1,1]:
            # Overlapping sleeves curl towards the body and have turned cuffs.
            z = .009 if s < 0 else .062
            path = [(x+s*.067,1.454,-.021),(x+s*.091,1.452,z*.32),
                    (x+s*.113,1.425,z*.53),
                    (x+s*.119,1.358,z),(x+s*.12,1.277,z+.014),
                    (x+s*.12,1.234,z+.013),(x+s*.109,1.203,z+.016),
                    (x+s*.113,1.175,z+.019),(x+s*.098,1.09,z+.027),
                    (x+s*.093,1.055-i*.018,z+.025)]
            pipe(path,[.036,.045,.052,.048,.041,.044,.041,.043,.038,.036],col,FABRIC,20)
            pipe([path[-1],(x+s*.089,1.023-i*.018,z+.023)],[.041,.04],col,FABRIC,20)
            pipe([(x+s*.089,1.023-i*.018,z+.023),(x+s*.089,1.019-i*.018,z+.023)],
                 .031,'4a3534',FABRIC)
            pipe([(x+s*.058,1.535,.019),(x+s*.044,1.481,.046),(x,1.438,.055)],
                 [.014,.016,.006],col,FABRIC)
        pipe([(x,1.45,.049),(x,1.35,.054),(x+tilt*.48,1.163,.047),
              (x+tilt,hem+.022,.058)],.006,col,FABRIC)
        for j in range(3 if i == 2 else 4):
            y = 1.401-.088*j
            bx = x+tilt*(1.5-y)/.72
            z = [.061,.059,.054,.054][j]
            if i == 1:
                pipe([(bx-.029,y,z-.002),(bx+.029,y,z-.002)],.008,'b57543',WOOD)
            else:
                pipe([(bx,y,z-.014),(bx,y,z+.007)],[.012,.009],brass)
        if i == 2:
            cloth([(1.14,.125,.073,-.01),(1.18,.123,.071,-.01)], True)
            box((x,1.16,.069),(.035,.021,.009),brass,.004,METAL)
    # Low leather shoes with a curved toe, sole, heel opening and instep.
    for i, x in enumerate([-.29,-.035,.25]):
        for s in [-1,1]:
            centre = x+s*.059
            for sole in (True, False):
                profile = ([(-.125,.034,.012),(-.10,.047,.012),(.083,.052,.012),(.121,.039,.012),(.134,.015,.008)]
                           if sole else [(-.121,.038,.046),(-.091,.043,.052),(-.016,.045,.047),(.032,.049,.034),
                                         (.077,.05,.027),(.113,.041,.022),(.132,.013,.008)])
                rings = [[(centre+w*cos(a)+s*z*.078,(.014 if sole else h+.016)-h*sin(a),z)
                          for a in np.arange(16)*tau/16] for z,w,h in profile]
                shell(rings,'432e27' if sole else ['96543b','51454a','a83e35'][i])
            pipe([(centre,.096,-.071),(centre,.115,-.071)],[.032,.026],'281f23')
            for z in [.021,.039]:
                height = .088 if z < .03 else .083
                pipe([(centre+dx,height-.019*(dx/.039)**2,z) for dx in np.linspace(-.039,.039,7)],
                     .003,'daae79',FABRIC)

def stove():
    # Checker colours and crown match the three supplied families.
    # Overlap bedding only, never two coplanar faces. Keep the source flue.
    box((0,.08,-.01),(.79,.16,.58),'796455',.017,GLAZE)
    box((0,.145,-.01),(.784,.027,.57),'a98f78',.009,GLAZE)
    for lo, hi, w, depth, cols, rows in [(.16,.88,.71,.55,6,6),(.94,1.72,.57,.48,5,6)]:
        centre = depth*.5-.30
        box((0,(lo+hi)*.5,centre),(w-.017,hi-lo,depth-.017),'948675',.015,GLAZE)
        h = (hi-lo)/rows
        for row in range(rows):
            y = lo+(row+.5)*h
            for j in range(cols):
                dye = 'ff0000' if (row+j)%2 else '00ff00'
                box(((j+.5)*w/cols-w/2,y,depth-.308),(w/cols-.002,h-.002,.016),dye,.004,GLAZE)
            for s in (-1,1):
                for j in range(4):
                    dye = 'ff0000' if (row+j+int(s>0)*(cols+1))%2 == 0 else '00ff00'
                    box((s*(.5*w-.008),y,depth-.316-(j+.5)*(depth-.016)/4),
                        (.016,h-.002,(depth-.016)/4-.002),dye,.004,GLAZE)
        box((0,hi-.006,centre),(w+.026,.029,depth+.023),'0000ff',.012,GLAZE)
    box((0,.91,-.01),(.77,.06,.58),'0000ff',.017,GLAZE)
    box((0,1.755,-.04),(.65,.07,.52),'0000ff',.018,GLAZE)
    pipe([(0,y,-.132) for y in [1.787,1.81,1.842,1.875,1.89,1.901]],
         [.179,.174,.153,.123,.113,.112],'0000ff',GLAZE,32)
    pipe([(0,1.90,-.132),(0,1.917,-.132)],[.083,.075],iron,METAL,32)
    # Cast iron frame with a rounded, recessed firebox, hinges and latch.
    box((0,.46,.258),(.39,.377,.035),iron,.017,METAL)
    box((0,.46,.276),(.343,.337,.022),'756250',.011,METAL)
    box((0,.46,.287),(.334,.326,.017),'4b4140',.008,METAL)
    box((0,.46,.296),(.26,.205,.018),'ffc06c',.008,FIRE)
    for s in (-1,1):
        x = .135*s
        pipe([(x,.35,.307),(x,.57,.307)],.009,iron)
        pipe([(-.144,.46+s*.108,.307),(.144,.46+s*.108,.307)],.009,iron)
        pipe([(-.168,.46+s*.117-.026,.294),(-.168,.46+s*.117+.026,.294)],.013,'ae7849')
    for x in [-.094,-.047,0,.047,.094]:
        pipe([(x,.354,.31),(x,.39,.313),(x,.409,.31)],[.008,.006,.003],iron)
        box((x,.315,.296),(.032,.009,.005),'201c1f',.003,METAL)
    pipe([(.158,.49,.284),(.158,.49,.327),(.205,.49,.327)],.009,brass)
    pipe([(.197,.49,.327),(.248,.49,.327)],[.014,.01],'66402c',WOOD)
    # A smaller kettle with a flat bearing ring fits the 10 cm hearth.
    copper = 'cd7345'
    pipe([(0,y,.23) for y in [.94,.948,.956,.972,.99,1.004,1.014,1.018]],
         [.034,.042,.044,.046,.044,.037,.028,.027],copper,METAL,32)
    pipe([(0,1.017,.23),(0,1.022,.23),(0,1.031,.23)],[.031,.03,.01],brass,METAL,24)
    pipe([(0,1.029,.23),(0,1.042,.23)],[.01,.007],iron)
    pipe([(.027,.979,.23),(.054,.99,.23),(.066,1.014,.23),(.089,1.021,.23)],[.018,.014,.008,.01],copper)
    pipe([(-.033,.996,.23),(-.061,1.01,.23),(-.072,.996,.23),(-.068,.977,.23),(-.037,.969,.23)],
         .005,copper)


def bench():
    # Original bench heights exactly. The near planks have individual eased edges.
    for k, color in enumerate(['9e693e','b88455','a86e42','b48050']):
        box((0,.84,-.2675+k*.165),(1.8,.08,.164),color,.009)
    box((0,.821,-.02),(1.77,.041,.641),'553623')
    for s in [-1,1]:
        box((s*.82,.754,-.022),(.111,.073,.583),'875432',.006)
        for x in [.816,.849]:
            pipe([(s*x,.836,.303),(s*x,.836,.313)],.005,'714733',WOOD)
    # Five small wheel rims. The three below lean in a slotted jig,
    # the pair being assembled rest flat on the worktop.
    box((0,.245,0),(1.41,.03,.119),'a97048')
    for z in [-.031,.031]:
        box((0,.269,z),(1.406,.02,.019),'956241')
    for j, x in enumerate([-.57,-.012,.556,-.643,-.405]):
        def pt(a,b,h=0):
            if j < 3:
                return x+a,.344+b,h
            return x+a,.895+h,.045+b
        angles = np.linspace(0,tau,41)
        pipe([pt(.073*cos(a),.073*sin(a)) for a in angles],.011,'463334',WOOD)
        pipe([pt(.061*cos(a),.061*sin(a)) for a in angles],.005,'c2834d',WOOD)
        for t in np.arange(4)*pi*.25:
            pipe([pt(s*cos(t),s*sin(t)) for s in [-.063,.063]],.0045,'d7a364',WOOD)
        pipe([pt(0,0,-.015),pt(0,0,.015)],.015,brass)
        pipe([pt(0,0,.014),pt(0,0,.018)],.006,iron)
    for x,a,c in [(.067,-.24,'b97c38'),(.159,-.1,'8d4128'),(.272,.015,'d9a865'),(.386,.31,'904d36')]:
        def pos(t):
            return x+t*sin(a),.896 + min(t,0.)*.10,.076+t*cos(a)
        pipe([pos(t) for t in [.112,.109,.091,.052,.022,.008]],
             [.01,.014,.016,.013,.011,.01],c,WOOD,16)
        pipe([pos(.014),pos(-.006)],.011,brass)
        pipe([pos(-.006),pos(-.095),pos(-.132)],[.005,.005,.0015],'918b7a')
    # Seat and lamp continue to use the supplied wood and transparent glass.
    for y in [.925,1.074]:
        pipe([(.72,y,-.2),(.72,y+.009,-.2)],.052,brass,METAL,24)
    for x in [.676,.764]:
        pipe([(x,.928,-.2),(x,1.076,-.2)],.004,brass)


def quilt():
    # A continuous stuffed cover over the existing mattress. The white return
    # folds back at the head, the lower edge rolls down inside the footboard.
    rows = []
    for t in np.linspace(0.,1.,69):
        f = min(1., t*12., (1.-t)*12.)
        z = -.484+t*1.416
        corners = max(0.,1.-f)
        points = []
        for a in np.arange(96)*tau/96:
            u = np.sign(cos(a))*abs(cos(a))**.37
            x = u*(.773-.051*corners)
            rise = -np.sign(sin(a))*abs(sin(a))**.57
            hem = np.clip((abs(x)-.69)/.083,0,1)
            seam = .012*np.exp(-((z+.314)/.018)**2)
            fold = .021*np.exp(-((z+.39)/.073)**2)
            fluff = .006*sin(8.*x+2.*z)+.005*cos(11.*x-5.*z)+.003*sin(14.*z+4.*x)
            ripple = .013*sin(21.*z+sin(4.*z))*hem**2
            y = (.468 + rise*(.053-.019*corners) - .069*hem*hem
                 + (fold-seam+fluff+ripple)*max(rise,0.))
            points.append((x,y,z+.004*sin(4.*x)*(1.-f)))
        rows.append(points)
    shell(rows,'ff0000',5)


def swing():
    # The surveyed seat had an unsupported back and the suspension stopped
    # 9 cm above the cushion. Let the V-lines meet eyelets in the side rails.
    pipe([(-.65,1.97,0),(.65,1.97,0)],.04,'d7bc91',6,32)
    for s in [-1,1]:
        x = s*.45
        pipe([(x,.443,-.216),(x,.925,-.295)],.018,'c9ae85',WOOD)
        box((x,.598,0),(.047,.036,.493),'c9ae85',.012)
        for z in [-.227,.204]:
            pipe([(x,.45,z),(x,.625,z)],.017,'d8b68c',WOOD)
            pipe([(x,.605,z),(x,.645,z)],[.02,.016],brass)
            pipe([(x,.635,z),(x,1.946,0)],.0095,'c9ac77',FABRIC)
            for y in [.654,.665,.676]:
                pipe([(x,y,.98*z),(x,y+.01,.98*z)],.012,'9c7244',FABRIC)
        pipe([(x,1.91,0),(x,1.946,0)],[.024,.021],brass)
        pipe([(x-.021,1.97,0),(x+.021,1.97,0)],.044,'b17e4b')
    box((0,.496,.016),(.933,.072,.405),'eddcbe',.034,FABRIC)
    box((-.264,.665,-.115),(.306,.28,.161),'db9783',.074,FABRIC)
    for j in range(5):
        box((.096+.062*j,.544,.014),(.062,.028,.394),'f2e8d1' if j%2 else 'c96b51',.006,FABRIC)


def oval(center,size,color,sides=16,mat=FABRIC):
    rings=[]
    for h in np.linspace(-1.5,1.5,10):
        rings.append([np.array(center)+np.array(size)*(cos(a)*cos(h),sin(h),sin(a)*cos(h))
                      for a in np.arange(sides)*tau/sides])
    shell(rings,color,mat)


def basket():
    # Bent cane lip and a round rush bed, on the original scratching post.
    pipe([(-.02,h,0) for h in [0.,.017,.086,.128]],[.194,.213,.235,.24],'ad7844',WOOD,40)
    for j in range(7):
        h=.023+.017*j
        p=[]
        for a in np.linspace(0,tau,109):
            r=.208+.28*h+.004*sin(26*a+pi*j)
            p.append((-.02+r*cos(a),h,r*sin(a)))
        pipe(p,.009,('c39456','cfa469','bd8e52')[j%3],WOOD,6)
    pipe([(-.02+.241*cos(a),.134,.241*sin(a)) for a in np.linspace(0,tau,65)],.012,'ddae71',WOOD)
    oval((-.02,.136,0),(.227,.039,.226),'ce7b52',32)
    for y in [.191,.743]:
        pipe([(.18,y,-.13),(.18,y+.016,-.13)],.05,'8c6338',WOOD,24)
    pipe([(.18+.044*cos(t),.207+.535*t/(54*tau),-.13+.044*sin(t)) for t in np.linspace(0,54*tau,433)],.011,'d6ac73',FABRIC,6)
    # Tucked paws, folded ears and a continuous tail.
    fur='999383'
    oval((-.056,.225,-.029),(.159,.09,.143),fur,32,7)
    tail=[(-.164,.194,-.08),(-.197,.188,-.066),(-.213,.183,0),
          (-.192,.178,.077),(-.145,.176,.143),(-.086,.173,.181),
          (-.019,.175,.186),(.018,.18,.174),(.032,.18,.167)]
    pipe(tail,[.031,.034,.034,.032,.031,.028,.024,.019,.005],'888176',7,16)
    for s in [-1,1]:
        oval((.105+s*.032,.18,.128),(.034,.022,.045),'e6d8bf')
    oval((.1,.235,.082),(.099,.082,.093),fur,32,7)
    for s in [-1,1]:
        x=.1+s*.064
        pipe([(x,.267,.066),(x,.299,.058),(x+.014*s,.335,.05)],
             [.038,.029,.003],fur,FABRIC)
        pipe([(x,.28,.089),(x,.299,.079),(x+.013*s,.326,.061)],
             [.015,.013,.002],'cf9385',FABRIC)
        x=.1+s*.039
        pipe([(x-.015,.25,.164+s*.006),(x,.246,.169),(x+.015,.25,.164-s*.006)],
             [.001,.003,.001],'403936',FABRIC)
        oval((.1+s*.014,.221,.167),(.024,.018,.014),'eadac3')
    oval((.1,.232,.18),(.008,.005,.004),'b57568')


def plant(x,y,z,kind,rotation,shelf=False):
    r=.085 if shelf else .09
    height=.11 if shelf else .12
    clay=['c8775a','8eaf99','99b5c8','e7d6b3'][kind] if not shelf else ['ff0000','00ff00','0000ff'][kind]
    pipe([(x,y+h,z) for h in [-height,-height+.01,-.023,-.02,-.004,0]],
         [r*.65,r*.71,r*.91,r,r,r*.97],clay,GLAZE,20)
    pipe([(x,y-.001,z),(x,y+.004,z)],r*.87,'634430',FABRIC,20)
    center=np.array((x,y,z))
    def blade(root,a,h,length,w,color,arch):
        d=np.array([cos(a),0,sin(a)])
        path=[]
        for t in (.0,.24,.54,.78,1.):
            u=max(.045,sin(pi*t)**.66)
            p=root+d*length*t+up*(h*t+arch*sin(pi*t))
            cross=np.array([-sin(a),0,cos(a)])
            normal=unit(np.cross(cross,d*length+up*(h+arch*pi*cos(pi*t))))
            path.append([p+u*w*(cos(theta)*cross+sin(theta)*normal*.22) for theta in np.arange(6)*tau/6])
        shell(path,color)
    for j in range([6,11,9,8][kind]):
        a=rotation+j*2.4
        f=.5+.5*sin(a*.82)
        blade(center,a,.042+f*[.04,.133,.107,.171][kind],.106-.045*f,[.023,.041,.03,.016][kind],
              ['4b843e','76a451','5e9349','92b452'][j%4],.033)
    if kind!=0:return
    colors=['e98776','f2c04d','bb8ad3']
    for j in range(3 if y<1. and rotation>1.35 else 4):
        a=rotation+j*2.4
        tip=center+np.array([.059*cos(a),(.124+.017*j)*(1.27 if y>1.05 else 1.),.055*sin(a)])
        pipe([center,tip],.003,'568440',FABRIC,6)
        for t in np.arange(6)*tau/6:
            dye=colors[int(rotation)%3] if j%2 else 'fbe3be'
            blade(tip,t+a,.019,.041,.016,dye,.009)
        oval(tip+up*.011,(.013,.011,.013),'edac43',8)


def plants():
    for k,positions in enumerate([
            [(.45,.27,0),(-.423,.27,-.154),(.345,.27,.289),(-.175,.67,-.243),(.264,.67,.143),(.084,1.07,-.086)],
            [(.078,.27,-.443),(-.225,.27,.39),(.276,.67,-.117),(-.198,.67,.225),(.033,1.07,.115)],
            [(-.225,.27,-.39),(.078,.27,.443),(.081,.67,-.289),(.052,.67,.295)],
            [(.345,.27,-.289),(-.423,.27,.154),(-.3,.67,-.015),(-.116,1.07,-.029)]]):
        for j,p in enumerate(positions):
            plant(*p,k,[.3,1.2,2.3,1.8,2.5,1.4][j]+.75*k)


def shelf():
    for j,(x,y,z,k) in enumerate([(.05,.32,0,0),(0,.64,.095,0),(.2,1.09,-.095,0),
            (.32,.32,0,1),(.30,.64,.095,1),(-.3,.32,0,2),(-.3,.64,.095,2),(-.25,1.09,-.095,2)]):
        plant(x,y,z,k,1.15+j*.25,True)


def build():
    bank, groups = bytearray(), {}
    for func in [coats, stove, bench, swing, quilt, basket, plants, shelf]:
        xyz.clear()
        normals.clear()
        paint.clear()
        triangles.clear()
        func()
        assert len(xyz) == len(normals) == len(paint)
        assert np.isfinite(xyz).all() and np.isfinite(normals).all()
        color = np.asarray(paint, 'f')/255
        raw = (np.asarray(xyz,'<f').tobytes()+np.asarray(normals,'<f').tobytes()+
               color.astype('<f').tobytes()+np.asarray(triangles,'<i').tobytes())
        packed = zlib.compress(raw, 9)
        groups[func.__name__] = [len(bank),len(packed),len(raw),len(xyz)]
        bank.extend(packed)
    header = json.dumps(groups).encode()
    target = Path(__file__).resolve().parents[2]/'game/terrain/rooms/decor/station.bin'
    target.write_bytes(struct.pack('<I',len(header))+header+bank)
    print(groups)


if __name__ == '__main__':
    build()

"""Daybook. +X faces the cashier. Every dimension is a fraction of a cafe tile.
Built against the four 312x288 cells and anchors in the shipped daybook.frames.
"""
import bpy
from math import sin,cos,pi,exp,sqrt
from mathutils import Vector

def build(paint,set_part):
    set_part('book')
    origin=Vector((6.5,4.5,0))
    def mesh(name,col,v,f,smooth=False):
        m=bpy.data.meshes.new(name)
        m.from_pydata(v,[],f)
        m.update()
        o=bpy.data.objects.new(name,m)
        bpy.context.scene.collection.objects.link(o)
        o.location=origin
        return paint(o,col,smooth)
    def loft(name,col,loops):
        n=len(loops[0])
        faces=[tuple(reversed(range(n)))]
        for j in range(len(loops)-1):
            for i in range(n):
                a=j*n+i;b=j*n+(i+1)%n
                faces.append((a,b,b+n,a+n))
        faces.append(tuple(range((len(loops)-1)*n,len(loops)*n)))
        o=mesh(name,col,[v for row in loops for v in row],faces,True)
        o.data.polygons[0].use_smooth=o.data.polygons[-1].use_smooth=False
    def case(name,col,profile,tilt=False):
        loops=[]
        for z,r,b in profile:
            ring=[]
            for k in range(4):
                a=(k+.5)*pi/2
                for i in range(11):
                    t=pi/2*(k+i/10)
                    x=(r-b)*sqrt(2)*cos(a)+b*cos(t)
                    y=(r-b)*sqrt(2)*sin(a)+b*sin(t)
                    ring.append((x,y,z-((.013+.133*x)*min(1,max(0,(z-.47)/.179)) if tilt else 0)))
            loops.append(ring)
        loft(name,col,loops)
    def lathe(name,col,profile,fn=lambda x,y,z:(x,y,z),n=40):
        loft(name,col,[[fn(r*cos(i*2*pi/n),r*sin(i*2*pi/n),z) for i in range(n)] for z,r in profile])
    def bar(name,col,p,q,r,n=12):
        a=Vector(p);d=Vector(q)-a
        rot=d.to_track_quat('Z','Y')
        lathe(name,col,[(0,r),(d.length,r)],lambda x,y,z:a+rot@Vector((x,y,z)),n)
    case('Foot shadow','819386',[(0,.443,.103),(.004,.463,.105),(.011,.474,.103),(.025,.47,.102)])
    case('Mint plinth','cdd9ca',[(.006,.469,.098),(.011,.478,.10),(.021,.488,.105),(.047,.494,.107),(.067,.495,.107),(.077,.490,.104),(.084,.478,.101),(.089,.465,.10),(.092,.449,.093),(.092,.422,.09)])
    case('Concave enamel','a8baab',[(.089,.447,.095),(.096,.435,.09),(.111,.428,.087),(.157,.421,.082),(.22,.414,.078),(.313,.408,.078),(.375,.411,.079),(.404,.417,.081),(.434,.43,.088),(.454,.444,.091)])
    case('Porcelain shoulder','fffaf0',[(.423,.404,.084),(.431,.434,.09),(.442,.453,.094),(.454,.47,.10),(.467,.48,.104),(.48,.484,.103),(.495,.484,.103),(.516,.478,.102),(.586,.46,.093),(.617,.45,.09),(.63,.445,.085),(.642,.437,.082),(.648,.42,.081),(.649,.414,.078),(.649,.40,.071),(.649,.36,.064)],True)
    # Cashier drawer with flared brass mounts and rounded pull.
    for d in [-1,1]:
        lathe('Handle mount','dda357',[(.404,.021),(.416,.026),(.423,.022),(.432,.012)],lambda x,y,z:(z,d*.133+x,.291+y),24)
        bar('Brass return','e3ab55',(.428,d*.133,.291),(.465,d*.133,.291),.0125)
        lathe('Rounded elbow','efba60',[(-.013,.003),(-.009,.010),(0,.0135),(.009,.010),(.013,.003)],lambda x,y,z:(.465+x,d*.133+y,.291+z),16)
    bar('Brass pull','ffb958',(.465,-.133,.291),(.465,.133,.291),.0132,20)
    # Guest side, radial stepped rim and twin leaves in low relief.
    medal=lambda x,y,z:(-z-.011,y*1.124,.269+x*.84)
    lathe('Medallion seat','93a698',[(.391,.153),(.406,.166),(.422,.167),(.432,.159),(.437,.147)],medal,48)
    lathe('Medallion lip','ffcf7a',[(.437,.144),(.444,.151),(.451,.152),(.459,.147),(.462,.136),(.462,.129),(.455,.122)],medal,48)
    lathe('Medallion centre','f1ac54',[(.45,.123),(.456,.123)],medal,48)
    for sign in [-1,1]:
        rows=[]
        for i in range(13):
            t=i/12
            w=.031*sin(pi*t)**.75+.001
            rows.append([(-.469-.008*sin(a*pi/6),sign*(.005+.104*t-.44*w*cos(a*pi/6)),.252+.053*t+.89*w*cos(a*pi/6)) for a in range(12)])
        if sign==1:rows=[list(reversed(r)) for r in rows]
        loft('Sprout','975c2b',rows)
    bar('Stem','915626',(-.473,0,.22),(-.473,0,.26),.009)
    # Customer bell on the centreline, only its button travels.
    def bell(x,y,z):return (-.37+.967*x,.967*y,.689+(z-.67)*.788)
    lathe('Bell apron','f1ebdb',[(.46,.065),(.544,.097),(.579,.119),(.624,.124),(.655,.123),(.660,.112)],bell)
    lathe('Patinated brass foot','3e5e51',[(.654,.115),(.672,.127),(.682,.128),(.686,.12),(.691,.112)],bell)
    lathe('Bell bead','c17b39',[(.688,.106),(.692,.117),(.697,.118),(.701,.111)],bell)
    lathe('Dome','f2bd74',[(.697,.105),(.700,.112),(.702,.113),(.704,.11),(.712,.109),(.723,.106),(.735,.102),(.744,.095),(.75,.09),(.757,.083),(.764,.074),(.770,.065),(.775,.056),(.780,.042),(.781,.028)],bell,48)
    lathe('Collar','ba7635',[(.777,.026),(.787,.029),(.794,.024)],bell)
    # Open binding with an arched sheet block, rising at the spine.
    def deck(x):return .649-.19*x
    def leaf(x,t):return deck(x)+.044+.026*sin(pi*(.021+.979*t))-.003*t
    def patch(name,col,x0,x1,y0,y1,z,nx=1,ny=1,convert=lambda x,y,z:(x,y,z)):
        verts=[]
        for k in range(ny+1):
            y=y0+(y1-y0)*k/ny
            for j in range(nx+1):
                x=x0+(x1-x0)*j/nx
                verts.append(convert(x,y,z(x,y)))
        faces=[]
        for k in range(ny):
            for j in range(nx):
                i=j+k*(nx+1)
                q=(i,i+1,i+nx+2,i+nx+1)
                faces.append(q if (x1-x0)*(y1-y0)>0 else q[::-1])
                if name in ('Reverse','Ribbon lining') or convert.__name__=='back':faces[-1]=faces[-1][::-1]
        mesh(name,col,verts,faces,True)
    def binding(name,col,x0,x1,y0,y1,h,base):
        rows=[]
        for i in range(25):
            y=y0+(y1-y0)*i/24
            rows.append([(x0,y,base(x0)),(x0,y,h(x0,y)),(x1,y,h(x1,y)),(x1,y,base(x1))])
        loft(name,col,rows)
    binding('Cradle','f3efde',-.197,.36,-.397,.397,lambda x,y:deck(x)+.004,lambda x:.622-.137*x)
    binding('Forest binding','507263',-.216,.376,-.462,.462,lambda x,y:deck(x)+.024,lambda x:deck(x)+.0005)
    def stroke(x,t,length,bend,fn,sgn,conv,seed):
        # Short, slightly bowed strokes follow the paper instead of straight floating quads.
        verts=[]
        for j in range(9):
            u=j/8
            y=(t+length*u)*sgn
            center=x+bend*sin(u*pi)+.0015*sin(6*u+seed)
            width=(.0037+.0024*sin(pi*u)**.36)*(.61 if seed>=10 else 1.)
            for xx in (center-width,center+width):
                verts.append(conv(xx,y,fn(xx,y)+.0019))
        faces=[(j,j+1,j+3,j+2) for j in range(0,16,2)]
        if (sgn<0)!=(conv.__name__=='back'):faces=[q[::-1] for q in faces]
        mesh('Writing','98a185' if seed>=10 else '758066',verts,faces,True)
    def rulings(fn,sgn,conv=lambda x,y,z:(x,y,z)):
        def line(col,x1,x2,t1,t2,h):
            patch('Ledger',col,x1,x2,t1*sgn,t2*sgn,lambda x,y:fn(x,y)+h,ny=9 if t2-t1>.22 else 3,convert=conv)
        # The shipped ledger is part filled. Leave the later rows free for the ink.
        entries=(.133,.163,.088) if sgn>0 else (.119,.15,.077,.132,.182,.095)
        for i in range(9):
            x=-.128+i*.055
            line('b49e7b',x,x+.0036,.037,.416,.001)
            if i>=len(entries):continue
            stroke(x+.027,.078,entries[i],.0035*cos(i*1.7),fn,sgn,conv,i)
            stroke(x+.013,.079,entries[i]*.76,.0023*sin(i*1.9),fn,sgn,conv,i+10)
            stroke(x+.027,.347,.034,.0015,fn,sgn,conv,i)
            stroke(x+.013,.347,.027,.001,fn,sgn,conv,i+10)
        for t in (.296,.315):
            line('ca765a',-.143,.311,t,t+.0056,.0021)
    for side in (-1,1):
        fn=lambda x,y:leaf(x,abs(y)/.437)
        binding('Ivory folios','e8cda4',-.195,.357,min(.004*side,.437*side),max(.004*side,.437*side),fn,lambda x:deck(x)+.023)
        patch('Parchment','faedcb',-.195,.357,.004*side,.437*side,lambda x,y:fn(x,y)+.0007,ny=24)
        rulings(fn,side)
    patch('Grosgrain ribbon','da785d', .274,.519,-.027,.027,
          lambda x,y:leaf(x,0)+.005+.003*sin(pi*(x-.274)/.245)-.030*max(0,(x-.38)/.139)**2,nx=14)
    patch('Ribbon lining','b55d48',.274,.519,.027,-.027,
          lambda x,y:leaf(x,0)+.003+.003*sin(pi*(x-.274)/.245)-.030*max(0,(x-.38)/.139)**2,nx=14)
    # Backing strip is visible inside the fold.
    binding('Spine','3e5b50',-.222,.390,-.020,.020,lambda x,y:deck(x)+.044,lambda x:deck(x)+.024)
    set_part('bell')
    origin=Vector((0,0,0))
    lathe('Button stem','ad6a31',[(-.067,.014),(-.026,.015),(-.019,.024)])
    lathe('Button rim','cd8b39',[(-.029,.034),(-.022,.042),(-.015,.046),(-.008,.045)])
    lathe('Push','ffdb91',[(-.008,.045),(-.003,.041),(.001,.036),(.002,.02)])
    set_part('page')
    # Local +X is across the sheet and -Y follows the spine (yaw 90).
    def turn(x,y,z):return (y,(.085-x)*1.01789,z)
    fn=lambda x,y:.026*sin(pi*y/.437)
    patch('Turning page','fff0cd',-.195,.357,.004,.437,fn,ny=21,convert=turn)
    rulings(fn,1,turn)
    patch('Reverse','f4dfb9',.357,-.195,.004,.437,lambda x,y:fn(x,y)-.001,ny=21,convert=turn)
    def back(x,y,z):return turn(x,y,2*fn(x,y)-z-.001)
    rulings(fn,1,back)

def finish(label,pt,n,base):
    # Baked soft edge light and contact shading for the vertex-colour palette.
    y,z=pt.y*.01-4.5,pt.z*.01
    c=n.z
    if label=='Bell apron':
        k=.98-.14*exp(-((z-.664)/.01)**2)
    elif label=='Concave enamel':
        k=1.049-.159*exp(-((z-.45)/.078)**2)+.082*exp(-((z-.12)/.058)**2)-.068*exp(-((z-.09)/.017)**2)
    elif label=='Porcelain shoulder':
        k=1.-.17*exp(-((z-.417)/.032)**2)-.026*max(0,c)
    elif label=='Mint plinth':
        k=.639+.361*min(1,max(0,(z-.032)/.058))
    elif label in ('Bell bead','Button rim','Dome','Push','Brass pull','Brass return','Medallion lip','Rounded elbow'):
        k=.96+.10*max(0,c)
        if label=='Dome':k-=.16*exp(-((z-.703)/.008)**2)
    elif label=='Parchment':
        k=1.015-.14*exp(-abs(y)*55)
    elif label=='Ivory folios':k=.97
    else:return base
    return bytes(max(0,min(255,round(i*k))) for i in base)

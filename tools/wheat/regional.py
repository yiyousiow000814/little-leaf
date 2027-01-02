"""Opt-in exterior variants for the six World740 villages (region IDs 2–7).

All construction is local to the survey frame. The existing wall, doorway
and landing solids are shared by both versions of each building.
"""
from math import ceil, cos, hypot, pi, radians, sin, tan
from random import Random
from shapely.geometry import Polygon

from mesh import shade

# Eave projection, pitch, wall surface, wall colours, roof and door colours.
PALETTES = {
    2: (.50, 33, 'Walls', 'dfe3e0 e8e6dc d3dcde', 'c97b50 bd7049', '6f8c9c 8a9a7a b0764f'),
    3: (.10, 24, 'Stone', 'b9ac8c afa486 c4b796', '8e6a56 977462', '38564a 5a4334 6f7f62'),
    4: (.80, 15, 'Walls', 'd9a765 dfb377 e4c08c', 'a65238 b05d42', '3f7a78 7a4a30 4f6a4a'),
    5: (.90, 27, 'Timber', '8b867b 7e796d 988f7f', '84906a 8a7a60', '6b4f38 4f6a66 8a6a3f'),
    6: (.70, 27, 'Walls', 'dcc18f e2cb9f d4b680', 'a25a47 ab6750', '35606a 6b4b35 7a3b32'),
    7: (.20, 23, 'Stone', 'e0d2ae d8c79f', '8f9796 9c8478', '7a3d30 5a6a4a b9914a'),
}
MODERN = {2099, 2311, 2484, 16587}
LIME = 'f1e5c9'
OAK = '65412e'


def layer(f,key):
    return f.sub(0,0,key=key)


def span_point(p,q,t):
    return tuple(a+(b-a)*t for a,b in zip(p,q))


def below(p,amount):
    return p[0],p[1],p[2]-amount


def sheet(f,a,b,c,d,tone,rng):
    """Laid from eave to ridge, standing seams folded out of each sheet."""
    n=max(1,ceil(hypot(a[0]-b[0],a[1]-b[1])/.384))
    for i in range(n):
        p,q=span_point(a,b,i/n),span_point(a,b,(i+1)/n)
        r,s=span_point(d,c,(i+1)/n),span_point(d,c,i/n)
        f.q(p,q,r,s,shade(tone,rng.uniform(.946,1.05)))
        if i:
            # Fold outward normal to both the steep skirt and flatter crown.
            dy,dz=s[1]-p[1],s[2]-p[2]
            l=hypot(dy,dz)
            dy,dz=-dz*(1 if dy>0 else -1)*.036/l,abs(dy)*.036/l
            def bead(v):return (v[0],v[1]+dy,v[2]+dz)
            f.q(p,s,bead(s),bead(p),shade(tone,.764))
            f.q(bead(p),bead(s),span_point(s,r,.044),span_point(p,q,.044),shade(tone,1.07))


def covering(f,a,b,c,d,tone,rng,shingle=False):
    """Staggered courses, half pieces at the verges, and raised butt edges."""
    rows=max(1,round(hypot(*[x-y for x,y in zip(d,a)])/(.286 if shingle else .35)))
    for j in range(rows):
        p,q=span_point(a,d,j/rows),span_point(b,c,j/rows)
        r,s=span_point(a,d,(j+1)/rows),span_point(b,c,(j+1)/rows)
        n=max(1,round(hypot(q[0]-p[0],q[1]-p[1])/(.25 if shingle else .31)))
        h=.04 if shingle else .028
        f.q(below(p,h+.005),below(q,h+.005),q,p,shade(tone,.646))
        for i in range(n+j%2):
            start=max(0,(i-.5*(j%2))/n)
            end=min(1,(i+1-.5*(j%2))/n)
            x,y=span_point(p,q,start),span_point(p,q,end)
            u,v=below(span_point(s,r,1-end),h),below(span_point(s,r,1-start),h)
            col=shade(tone,rng.uniform(.902,1.073) if shingle else rng.uniform(.942,1.06))
            if j==0 and not shingle:
                mid=below(span_point(x,y,.5),-.044)
                f.tri(x,mid,v,col)
                f.tri(mid,u,v,col)
                f.tri(mid,y,u,shade(col,.956))
                f.tri(x,y,mid,shade(col,.693))
            else:
                f.q(x,y,u,v,col)


class Style:
    def __init__(self,region,p,avoid):
        self.region=region
        self.key=k=p['id']
        self.kind=p['kind']
        self.avoid=avoid
        self.overhang,self.pitch,self.wall,plaster,cover,door=PALETTES[region]
        self.rng=rng=Random(k*781+region)
        def pick(options):
            values=options.split()
            return rng.choices(values,weights=(6,3,1)[:len(values)])[0]
        self.plaster=pick(plaster)
        self.tile=pick(cover)
        self.door=pick(door)
        self.shutter={2:'7593a3',3:'45584d',4:'3f7a78',5:'5c6961',6:'41696f',7:'71443c'}[region]
        self.trim={2:'e4e1ce',3:'e4d6af',4:'784834',5:'60412f',6:'573627',7:'e5d7b2'}[region]
        self.red_barn=(self.kind=='barn' or k==2004) and region==7
        self.dwelling=self.kind in ('house','cabin') and not p.get('name')
        if self.red_barn:
            self.wall='Timber'
            self.plaster=pick('a44939 9c4739 b05b43')
        if k in MODERN:
            self.wall='Walls'
            self.plaster='dbd9ca'
            self.door='4c7276'
            self.trim='50686f'
            self.tile='8e989a'
        if k==1952:self.overhang=1.23
        if k==2001:self.overhang=1.08

    def roof(self,f,a,h,top,primary):
        k=self.key
        if a['roof'] in ('glass','flat','grassroof') or k==2494:
            return False
        w,d=a['w'],a['d']
        hip=self.region==4 and k not in MODERN
        clip=self.region==2
        metal=self.region==7 or k in MODERN
        gambrel=self.region==7
        if hip and d>w:
            f=f.sub(0,0,0,pi/2)
            w,d=d,w
        ext=self.overhang
        W,D=w*.5+ext,d*.5+ext
        eave=h-min(.54,ext*tan(radians(self.pitch))+.058)
        if gambrel:eave=h-.32
        # Low-pitch houses carry the last course of height in their chimney.
        # Buildings without a flue keep the survey elevation at the ridge.
        high=top-.097
        if primary and self.has_flue() and self.region in (3,4):
            high=min(high,max(h+.714,top-1.32,eave+D*tan(radians(self.pitch))))
        if not gambrel:eave=max(eave,h+.026-ext*(high-h)/(D-ext))
        rise=high-eave
        timber=layer(f,'Timber')
        r=layer(f,'Iron' if metal else 'Timber' if self.region==5 else 'Roofs')
        tone=self.tile
        ridge=max(.056,W-D) if hip else W
        if clip:ridge=W-min(.263*W,.326*D)
        if gambrel:
            # Solve the two slopes against the measured ridge height.
            knee=(rise-D*tan(radians(23)))/(tan(radians(72))-tan(radians(23)))
            knee=min(D*.287,max(D*.107,knee))
            bend=rise*min(.778,max(.438,knee*tan(radians(72))/rise))
            brk=1-knee/D
        elif clip:
            brk=.343
            bend=rise*(1-brk)
        else:
            brk=bend=0
        def panel(a,b,c,d):
            # Choose the up-facing winding for both the long pitches and hips.
            if (b[0]-a[0])*(d[1]-a[1])<(b[1]-a[1])*(d[0]-a[0]):
                a,b,c,d=b,a,d,c
            if metal:sheet(r,a,b,c,d,tone,self.rng)
            else:covering(r,a,b,c,d,tone,self.rng,self.region==5)
            # A continuous underside seals the small reveal under folded edges.
            timber.q(below(d,.091),below(c,.091),below(b,.091),below(a,.091),OAK)
        for side in (-1,1):
            a0=(-side*W,side*D,eave)
            b0=(side*W,side*D,eave)
            c0=(side*ridge,0,high)
            d0=(-side*ridge,0,high)
            if brk:
                a1=(-side*W,side*D*brk,eave+bend)
                b1=(side*W,side*D*brk,eave+bend)
                panel(a0,b0,b1,a1)
                panel(a1,b1,c0,d0)
                if gambrel:
                    r.rod(a1,b1,.051,shade(tone,.89),n=5)
            else:
                panel(a0,b0,c0,d0)
            timber.b(0,side*D,eave-.083,2*W,.089,.162,self.trim)
            n=ceil(w/.754)
            for i in range(n):
                timber.b((i+.5)*w/n-w*.5,side*(D-ext*.5),eave-.127,.091,ext,.108,OAK)
            if hip or clip:
                tip=(side*ridge,0,high)
                cut=D*brk if clip else D
                l,r0=(side*W,-side*cut,eave+bend),(side*W,side*cut,eave+bend)
                panel(l,r0,tip,tip)
                for j in (l,r0):r.rod(j,tip,.079,shade(tone,.93),n=7)
            if hip:continue
            g=f.sub(side*w*.5,0,0,-side*pi/2,key=self.wall)
            # The clipped end has a rectangular attic with angled corners.
            outline=[(-D,eave)]
            if brk:outline.append((-D*brk,eave+bend))
            if not clip:outline.append((0,high))
            if brk:outline.append((D*brk,eave+bend))
            outline.append((D,eave))
            for (x,z),(u,v) in zip(outline,outline[1:]):
                g.tri((0,0,eave),(x,0,z),(u,0,v),self.plaster)
                timber.rod((W*side,-x*side,z-.067),(W*side,-u*side,v-.067),.087,self.trim,n=5)
            if self.region==6:
                layer(g,'Timber').b(0,.039,eave+.154,d,.157,.163,self.trim)
            head=bend if clip else rise
            if head>1.47 and d>3.43 and self.kind not in ('warehouse','ware','shed','factory'):
                self.window(g,0,eave+head*.435,.791,self.shutter,False,True)
        if metal:
            r.b(0,0,high+.019,2*ridge,.201,.156,shade(tone,.93))
        else:
            r.rod((-ridge,0,high),(ridge,0,high),.097,shade(tone,.954),n=8)
            for j in range(ceil(2*ridge/.49)):
                x=-ridge+j*.49
                r.rod((x,0,high-.01),(x+.039,0,high-.01),.102,shade(tone,1.059),n=6)
        return True

    def has_flue(self):
        return self.kind=='house' and self.key not in (2017,2004,2002,11258)

    def flue(self,f,a,h,total):
        # Keep the surveyed outlet under the steam at the riverside kitchen.
        q=f.sub(a['w']*.288,-a['d']*.213,key='Stone')
        colour='b3a585' if self.region==3 else 'a78f77'
        q.b(0,0,(h+total)*.5-.119,.579,.545,total-h+.015,colour)
        for z,w,t in ((-.425,.611,.076),(-.288,.716,.117)):
            q.b(0,0,total+z,w,w-.032,t,shade(colour,1.154))
        m=layer(q,'Iron')
        for x in ((-.142,.142) if self.region==3 else (0,)):
            m.rod((x,0,total-.269),(x,0,total-.034),.112,'944e37',.097,9)
            m.rod((x,0,total-.059),(x,0,total-.006),.119,'b46545',n=9)
            m.rod((x,0,total-.01),(x,0,total),.082,'624330',n=8)

    def shed_cover(self,f,a,h,total):
        # Pressed metal drip edge and separate sheet joints over the loading bays.
        w,d=a['w'],a['d']
        q=layer(f,'Iron')
        q.b(0,0,h+(total-h)*.5,w+.244,d+.244,total-h-.086,'a8aca6')
        q.b(0,0,total-.073,w+.395,d+.395,.075,self.tile)
        for i in range(ceil(w/.581)+1):
            x=w*(i/ceil(w/.581)-.5)
            q.b(x,0,total-.018,.039,d+.382,.036,'6d7c7b')
        for side in (-1,1):
            q.b(0,side*(d*.5+.145),h+.118,w+.331,.089,.126,self.trim)
            q.b(side*(w*.5+.145),0,h+.118,.089,d+.331,.126,self.trim)

    def granary(self,p,base,h):
        # Vary corrugation bands and a few oxidised runs on otherwise
        # galvanised bins. Keep each drum and its ladder in the original place.
        from mesh import Frame
        a=p['parts'][0]
        f=Frame(a['x'],a['y'],base,a['angle'],'Iron')
        count=max(2,round(h/1.22))
        rx,ry=a['w']*.5+.012,a['d']*.5+.012
        def at(j,z):
            t=j*pi/18
            return rx*cos(t),ry*sin(t),z
        colour=self.rng.choice(['818c89','909791','838781','90857b'])
        for j in range(36):
            for i in range(1,count):
                z=h*i/count
                f.q(at(j,z-.018),at(j+1,z-.018),at(j+1,z+.018),at(j,z+.018),colour)
            if self.rng.random()<.17:
                z=h-.289
                p0,p1=at(j,z),at(j+1,z)
                f.tri(p0,span_point(p0,p1,.18),at(j,z-self.rng.uniform(.257,.845)),'996d53')

    def window(self,f,x,z,width,colour,shutters,attic=False):
        region=self.region
        school=self.kind=='school' and not attic
        factory=self.key in MODERN
        w=min(width,.907 if region==3 and not school else 1.164 if region==7 else width)
        if attic:w=.758
        if not school and region==3:z-=.047
        if self.kind=='barn' and not attic:z+=.387
        h=(.814 if attic else 1.786 if school else .896 if self.kind=='barn' else
           1.189 if region==3 else 1.264 if region==6 else 1.392)
        stone=region==3
        colour=self.shutter if region in (2,4) else self.trim
        p=f.sub(x,0,z,key='Iron' if factory else 'Timber')
        lintel=layer(p,'Stone' if stone or region==7 else 'Timber')
        bright=LIME if region in (2,3,7) else self.trim
        p.b(0,.047,0,w+.162,.112,h+.184,'594331')
        p.b(0,.118,0,w+.061,.066,h+.067,bright)
        layer(p,'Windows').q((-w/2,.153,-h/2),(w/2,.153,-h/2),(w/2,.153,h/2),(-w/2,.153,h/2),
                              self.rng.choice(['90a7a4','819e9f','95aeae','738e92']))
        n=4 if school else 3 if factory or w>1.57 else 2
        for i in range(n+1):
            p.b(w*(i/n-.5),.171,0,.047,.058,h+.079,bright)
        for r in ([-.5,-.169,.189,.5] if school else [-.5,.103,.5]):
            p.b(0,.171,h*r,w+.076,.063,.048,bright)
        lintel.b(0,.131,-h*.5-.096,w+.288,.303,.124,bright)
        lintel.b(0,.118,h*.5+.097,w+(.437 if stone else .262),.266,.176 if stone else .117,bright)
        if stone:
            for side in (-1,1):
                lintel.b(side*(w*.5+.081),.09,0,.111,.214,h+.079,'e6d8b8')
        if shutters and region in (2,4) and not attic:
            sw=min(.414,w*.37)
            for side in (-1,1):
                leaf=p.sub(side*(w*.5+.099),.161,0,side*self.rng.uniform(.074,.293),key='Paint')
                leaf.b(side*sw*.5,0,0,sw,.079,h+.081,shade(colour,.786))
                for j in range(3):
                    leaf.b(side*sw*(j+.5)/3,.047,0,sw/3-.01,.035,h+.051,
                           shade(colour,self.rng.uniform(.91,1.108)))
                for sign in (-1,1):
                    leaf.b(side*sw*.5,.073,sign*h*.367,sw,.048,.091,colour)
                    layer(leaf,'Iron').b(side*sw*.22,.103,sign*h*.367,sw*.52,.027,.043,'433f37')

    def edge(self,f,length,h,storeys):
        q=layer(f,'Timber')
        if self.region==3:
            block=layer(f,'Stone')
            count=round(h/.346)
            for i in range(count):
                block.b(.079,.041,(i+.5)*h/count,.293 if i%2 else .187,.18,h/count-.009,
                        shade(self.plaster,1.13 if i%3 else 1.085))
        elif self.region in (5,6) or self.red_barn:
            q.b(.028,.036,h*.5,.158,.176,h,self.trim)
        if self.region in (2,3,7) and not self.red_barn:return
        for i in range(storeys):
            z=h-3*(storeys-i-1)-.154
            q.b(length*.5,.031,z,length,.17,.151,self.trim)

    def base(self,f,lo,hi):
        if self.region not in (3,6,7) or self.red_barn:return False
        span=hi-lo
        stone=layer(f,'Stone')
        # The dark river masonry continues below the recorded floor plane.
        # Vary the high-water lines with the age of each lime wash.
        river=self.region==6
        top=.827 if river else .34
        colour='938979' if river else 'a09378' if self.region==3 else 'b1a48a'
        stone.b((lo+hi)*.5,.011,(top-.78)*.5,span,.208,top+.78,colour)
        stone.b((lo+hi)*.5,.037,top,span,.257,.092,shade(colour,1.233))
        if river:
            for i,z in enumerate((.177,.342,.488)):
                z+=.026*sin(self.key*1.16+i)
                stone.b((lo+hi)*.5,.115,z,span,.012,.029+.017*i,('746e5e','7b796a','827e71')[i])
            layer(f,'Timber').b((lo+hi)*.5,.032,top+.071,span,.151,.126,self.trim)
        return True

    def entry(self,entry,w,h,kind):
        if self.region==3:
            q=layer(entry,'Stone')
            q.b(0,.144,h+.095,w+.71,.312,.215,'eddfbc')
            for s in (-1,1):q.b(s*(w*.5+.117),.061,h*.5,.134,.251,h,'d7c7a6')
        if self.region==6 and self.dwelling:
            # Treads below the original collision sill follow a sloping approach.
            q=layer(entry,'Stone')
            reach=self.depth(q,-w/2-.231,w/2+.231,1.58)
            for i in range(4):
                end=.639+i*.293
                if end>reach:break
                q.b(0,end-.146,-.121-i*.155,w+.404,.292,.216,shade('a7a18d',1-.034*i))
                q.b(0,end,-.041-i*.155,w+.445,.051,.066,'d5c7a6')

    def depth(self,f,lo,hi,reach):
        if self.avoid is None:return reach
        # Leave road, pavement and the next wing clear. Begin beyond the
        # rounding error in the mapped facade contour.
        def clear(d):
            pts=[f.at(x,y)[:2] for x,y in ((lo,.098),(hi,.098),(hi,d),(lo,d))]
            return not self.avoid.intersects(Polygon(pts))
        if clear(reach):return reach
        low,high=.1,reach
        for _ in range(6):
            mid=(low+high)/2
            if clear(mid):low=mid
            else:high=mid
        return low

    def porch(self,f,L,centre,w,gaps):
        if self.region not in (4,5) or not (self.dwelling or self.key==1952):return
        lo,hi=.145,L-.145
        for a,b in gaps:
            if b<=centre:lo=max(lo,b+.081)
            if a>=centre:hi=min(hi,a-.081)
        if hi-lo<2.12:return
        lake=self.region==5
        reach=1.7 if lake else 1.9
        depth=self.depth(f,lo,hi,reach)
        if depth<.81:
            lo,hi=max(lo,centre-1.76),min(hi,centre+1.76)
            depth=self.depth(f,lo,hi,reach)
            if depth<.76:return
        length=hi-lo
        mid=(hi+lo)*.5
        q=layer(f,'Timber')
        q.b(mid,depth-.124,2.517,length,.154,.179,self.trim)
        q.b(mid,depth*.5,-.101,length,depth,.192,'89725a' if lake else 'af9470')
        if lake:
            n=ceil(depth/.166)
            for i in range(n):
                q.b(mid,depth*(i+.5)/n,-.02,length,depth/n-.008,.068,
                    shade('a28962',self.rng.uniform(.92,1.086)))
            q.b(mid,depth-.051,-.244,length,.135,.224,self.trim)
        n=ceil(length/3.05)
        posts=[]
        for j in range(n+1):
            x=lo+length*j/n
            if abs(x-centre)<w*.5+.374:continue
            posts.append(x)
            q.b(x,depth-.124,.995,.143,.154,3.072,self.trim)
            q.b(x,depth*.5,2.588,.119,depth,.114,self.trim)
            q.rod((x,depth-.124,2.078),(x,depth-.565,2.53),.061,self.trim,n=5)
            if not lake:layer(q,'Stone').b(x,depth-.124,.189,.211,.221,.378,'c9b18d')
        for a,b in zip(posts,posts[1:]):
            if a<centre<b:continue
            if lake:
                q.b((a+b)*.5,depth-.124,.899,b-a,.101,.108,self.trim)
                for j in range(1,ceil((b-a)/.24)):
                    q.b(a+j*(b-a)/ceil((b-a)/.24),depth-.124,.448,.051,.055,.899,'866951')
        y=depth
        a,b,c,d=(hi,y,2.65),(lo,y,2.65),(lo,0,3.047),(hi,0,3.047)
        covering(layer(f,'Timber' if lake else 'Roofs'),a,b,c,d,self.tile,self.rng,lake)
        q.q(below(d,.078),below(c,.078),below(b,.078),below(a,.078),OAK)
        q.b(mid,y,2.598,length,.087,.105,self.trim)

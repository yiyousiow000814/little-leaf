"""Road 21 close fittings. All dimensions in original model space."""
import numpy as np
from math import sin,cos,tau,pi

class Accents:
    def __init__(self):
        self.sections=[]

    def tube(self,p,q,r,color,n=12):
        p,q=np.array(p),np.array(q)
        length=np.linalg.norm(q-p)
        self.turn(p,[(0,0),(r,0),(r,length),(0,length)],color,n,axis=(q-p)/length)

    def turn(self,p,profile,color,n=40,axis=(0,1,0),twist=.0,petals=.0):
        profiles=np.array(profile)
        r=profiles[:,0,None]
        y=profiles[:,1,None]
        up=np.array(axis,float)
        u=np.cross(up,[0,0,1] if abs(up[2])<.9 else [1,0,0])
        u/=np.linalg.norm(u)
        v=np.cross(up,u)
        a=tau*np.arange(n+1)/n
        a=a+twist*y
        s=np.cos(a*5)*petals+1
        radial=np.cos(a)[...,None]*u+np.sin(a)[...,None]*v
        point=p+radial*(r*s)[...,None]+up*y[...,None]
        # Radial interpolation across each ring but distinct crease normals.
        normal=np.diff(y,axis=0)[...,None]*radial[:-1]-up*np.diff(r,axis=0)[...,None]
        normal/=np.maximum(np.linalg.norm(normal,axis=-1,keepdims=True),1e-9)
        q=np.stack((point[:-1,:-1],point[1:,:-1],point[1:,1:],point[:-1,1:]),axis=-2)
        ns=np.stack((normal[:,:-1],normal[:,:-1],normal[:,1:],normal[:,1:]),axis=-2)
        ix=[0,1,2,0,2,3]
        xyz=q[:,:,ix,:].reshape(-1,3,3)
        normals=ns[:,:,ix,:].reshape(-1,3,3)
        keep=np.linalg.norm(np.cross(xyz[:,1]-xyz[:,0],xyz[:,2]-xyz[:,0]),axis=1)>1.e-10
        c=np.array(list(bytes.fromhex(color+'ff')))/255.
        self.sections.append((xyz[keep],normals[keep],np.tile(c,(keep.sum(),3,1))))

    def stone(self,x,z,w,d,h,k):
        # Tool marks interrupt the two chamfers on a dressed block.
        pts=np.array([[-.42,-.5],[.42,-.5],[.5,-.42],[.5,.42],[.42,.5],[-.42,.5],[-.5,.42],[-.5,-.42]])
        pts+=np.random.default_rng(453+k).uniform(-.032,.032,pts.shape)
        color=['a39285','aba998','8f9ba0'][k]
        rings=[]
        for ht,factor in [(0,.95),(.009,1),(h-.015,1),(h,.92)]:
            rings.append(np.array([[x+u*w*factor,.72+ht,z+v*d*factor] for u,v in pts]))
        xyz=[]
        for i in range(8):
            for a,b in zip(rings,rings[1:]):
                xyz.extend([[a[i-1],a[i],b[i]],[a[i-1],b[i],b[i-1]]])
            xyz.append([rings[-1][i-1],rings[-1][i],[x,.72+h,z]])
        xyz=np.array(xyz)
        normals=np.cross(xyz[:,2]-xyz[:,0],xyz[:,1]-xyz[:,0])
        normals/=np.maximum(np.linalg.norm(normals,axis=1,keepdims=True),1e-10)
        ink=np.array(list(bytes.fromhex(color+'ff')))/255.
        self.sections.append((xyz,np.repeat(normals[:,None],3,axis=1),np.tile(ink,(len(xyz),3,1))))

    def mill(self):
        # Stationary grooved stone, dished runner and feed eye.
        self.turn([0,.415,0],[(0,0),(.365,0),(.39,.01),(.399,.03),(.399,.18),(.39,.2),(.37,.204),(.352,.196),(.348,.182),(.34,.174),(.317,.174),(.302,.2),(0,.2)],'998c7b',64)
        self.turn([0,.607,0],[(0,0),(.253,0),(.27,.012),(.27,.158),(.257,.175),(.21,.18),(.091,.169),(.052,.146),(.049,.085),(0,.085)],'bbb8ad',64)
        self.turn([0,.61,0],[(.265,0),(.27,.002),(.27,.01),(.265,.012)],'685d50',48)
        self.turn([.20,.756,0],[(0,0),(.022,0),(.026,.04),(.014,.053),(.018,.19),(.023,.207),(.021,.226),(.013,.238),(0,.24)],'976340',20)
        self.turn([.20,.785,0],[(.025,0),(.029,.003),(.029,.018),(.024,.02)],'695438',16)
        for i in range(23):
            a=i*2.399
            r=.044*(i/23)**.5
            self.turn([r*cos(a),.73+.013*(1-r/.044),r*sin(a)],[(0,0),(.009,.005),(.008,.012),(0,.015)],'e1bf88',8)
        # Keep the lower block but cut back the original wood plinth where the catch pot stands.
        self.turn([0,0,0],[(0,0),(.307,0),(.33,.027),(.331,.061),(.31,.077),(.306,.366),(.385,.39),(.39,.407),(.375,.42),(0,.42)],'91664b',28)
        for h in [.086,.321]:
            self.turn([0,h,0],[(.306,0),(.317,.004),(.317,.023),(.306,.025)],'665340',32)
        self.turn([-.33,0,.33],[(0,0),(.10,0),(.121,.018),(.139,.196),(.145,.209),(.145,.218),(.128,.219),(.119,.205),(.102,.052),(0,.046)],'ad7350',28)
        self.turn([-.33,.178,.33],[(0,0),(.123,0),(.123,.006),(0,.006)],'f1dcad',32)

    def press(self):
        # The source has a plain drive axle. A continuous helical thread
        # passes behind the original turning bar at the original pitch centre.
        p=np.array([[.05*cos(i*.305),.88+.00235*i,.05*sin(i*.305)] for i in range(175)])
        for a,b in zip(p,p[1:]):
            if abs(a[1]-1.18)>.025:self.tube(a,b,.009,'b18357',7)
        for y,r in [(.796,.107),(1.29,.104)]:
            self.turn([0,y,0],[(.048,0),(r-.012,0),(r,.009),(r,.033),(r-.008,.042),(.048,.043)],'6c5444',24)
        for i in range(22):
            x,z=.269*cos(i*tau/22),.269*sin(i*tau/22)
            self.tube([x,.36,z],[x,.802,z],.003,'67442e',5)
        for x in [-.416,.416]:
            for y in [.382,1.374,1.441]:
                self.tube([x,y,.044],[x,y,.096],.017,'896b45',10)

        # Removed interlocking proxies under the press. Rest all nine fruit
        # directly on the floor rather than balancing one on a single point.
        for i in range(9):
            p=[-.353+.089*(i%3),.039,.200+.085*(i//3)]
            self.turn(p,[(0,-.039),(.023,-.039),(.04,-.015),(.038,.016),(.024,.034),(.011,.028),(0,.022)],['c38942','a64432','acba56'][i%3],14,petals=.035)
            self.tube(np.array(p)+[0,.025,0],np.array(p)+[.006,.043,.005],.0026,'6a4021',5)

    def crate(self):
        # The earlier blocks floated five centimetres apart and the rows
        # of produce ran straight through the bases of the next crates.
        shades=['ac5838','cd753f','e5b348','90a645','bcc555']
        for j,(x,y) in enumerate([(-.375,0),(.375,0),(-.375,.36),(.375,.36),(-.075,.72)]):
            for i in [-1,1]:
                for k in [-1,1]:
                    a=x+.313*i
                    self.tube([a,y,.218*k],[a,y+(.361 if j<4 else .307),.218*k],.026,'976344',6)
                for y0 in [.065,.164,.273]:
                    self.tube([x+.309*i,y+y0,.238],[x+.309*i,y+y0,.254],.006,'62493b',8)
            for i in range(9):
                a=i*5+j
                px=x+(i%3-1)*.204+.013*sin(a)
                pz=(i//3-1)*.145+.009*cos(a)
                r=.059+.011*sin(a*7+.27)
                py=y+.29-r*.10
                profile=[(r*u,r*v) for u,v in [(0,-.64),(.57,-.72),(.8,-.49),(1,.04),(.99,.31),(.76,.76),(.44,.85),(.14,.64),(0,.56)]]
                self.turn([px,py,pz],profile,shades[j if i%4 else min(4,j+1)],14,twist=.33,petals=.04)
                self.tube([px,py+.54*r,pz],[px+.014*sin(a),py+.99*r,pz+.004],.0034,'684432',6)

    def masonry(self):
        for k,(x,z,w,d,h) in enumerate([(-.5,-.05,.30,.22,.14),(-.18,-.06,.24,.24,.1),(.14,-.07,.32,.26,.16)]):
            self.stone(x,z,w,d,h,k)
            start=-.49+.34*k
            self.turn([start,.747,.17],[(0,-.05),(.025,-.05),(.03,-.042),(.029,.016),(.013,.048),(0,.061)],'606874',10,axis=(0.,0.,1.))
            self.turn([start,.747,.17],[(0,0),(.014,0),(.013,.065),(.009,.113),(.014,.212),(.012,.224),(0,.226)],'aa7545',12,axis=(1.,0.,0.))
            for off in [.044,.187,.195,.203]:
                self.tube([start+off,.747,.17],[start+off+.005,.747,.17],.014,'7b5232',10)

    def coat(self):
        for x in [-.38,0.]:
            for side in [-1.,1.]:
                self.tube([x+side*.087,1.535,.03],[x+side*.034,1.721,.017],.006,'906947')
            self.tube([x,1.707,.011],[x,1.707,.035],.014,'ac8951')
        self.tube([.38,1.487,.006],[.38,1.749,.012],.012,'60462f')
        self.tube([.38,1.608,.01],[.38,1.608,.075],.012,'60462f')
        for k in range(4):self.tube([.38,1.36-k*.128,.087],[.38,1.36-k*.128,.098],.012,'c18b46',9)

    def save(self,lib):
        return lib.store(b''.join(np.concatenate(part).astype('<f4').tobytes() for part in zip(*self.sections)))

def build(lib):
    table=lib.index['craft']={}
    for key,action,total,parts in [
        ('磨豆的小石磨','mill',1404,[]),
        ('苹果榨汁的木螺旋','press',3072,[[0,1992]]),
        ('装果子的木箱堆','crate',4830,[[0,780]]),
        ('石匠的锤子和石样','masonry',276,[[0,60],[228,276]]),
        ('挂着旧路牌和帽子的架子','coat',1312,[[0,1312]])]:
        geo=Accents()
        getattr(geo,action)()
        table[key]=[total,parts,geo.save(lib)]

"""Small native 3D forms for the canyon floodplain. Y-up, metres."""
import numpy as np
from math import sin,cos,tau

def prototypes(kind,variant):
    rng=np.random.default_rng(1740+variant)
    uniform=rng.uniform
    verts,colors,tris=[],[],[]
    def vert(p,c,flex=0.):
        verts.append(p)
        colors.append([*np.clip(c,0,255),255*flex])
        return len(verts)-1
    def mass(pos,rad,low,high,n=6,flex=0):
        rings=[]
        base=uniform(0,tau)
        for i,(y,r) in enumerate([(-.94,.43),(-.27,1),(.48,.86),(.92,.41)]):
            row=[]
            for j in range(n):
                a=base+j*tau/n+.12*i+uniform(-.15,.15)
                rr=r*uniform(.79,1.16)
                q=np.array([rr*cos(a),y+uniform(-.12,.12),rr*sin(a)])
                tint=np.array(low)+(np.array(high)-low)*(.5+.5*y)
                row.append(vert(q*rad+pos,tint*uniform(.91,1.07),flex*(.68+y*.31)))
            if rings:
                last=rings[-1]
                for j in range(n):
                    tris.extend([(last[j-1],last[j],row[j]),(last[j-1],row[j],row[j-1])])
            rings.append(row)
        for row in [rings[0],rings[-1]]:
            for j in range(2,n):tris.append((row[0],row[j-1],row[j]))
    def limb(a,b,r,t):
        n=len(verts)
        for end,w in ((a,r),(b,t)):
            for j in range(6):
                angle=tau*j/6
                vert(end+w*np.array([cos(angle),0,sin(angle)]),[109+14*cos(angle),75,50])
        for i in range(6):
            j=(i+1)%6
            tris.extend([(n+i,n+i+6,n+j),(n+j,n+i+6,n+j+6)])
    def sprig(origin,span,n):
        for i in range(n):
            a=i*2.4
            p=np.array([sin(a),uniform(.14,1.02),cos(a)])
            p/=np.linalg.norm(p)
            base=origin+span*p*.49
            mid=base+span*p*.29
            w=span*np.array([cos(a),uniform(.01,.17),-sin(a)])*.122
            tip=base+span*(p*.48+[0,.085,0])
            c=[143,163,69]
            u=vert(base,[69,104,45],.2)
            vert(mid-w,c,.43)
            vert(mid+w,c,.43)
            vert(tip,[195,197,87] if i%3 else [222,197,98],.55)
            tris.extend([(u,u+1,u+2),(u+2,u+1,u+3)])
    if kind=='cobble':
        # Broad shared facets, rounded shoulders and a flat, buried sole.
        # Keep each ring in register so highlights don't break into spikes.
        n=10
        width,depth,rise,tilt=[(.59,.37,.295,.052),(.53,.45,.346,-.061),
                              (.64,.34,.235,-.045),(.55,.405,.275,.043)][variant]
        for row,(y,r) in enumerate([(-.9,.71),(-.16,1.),(.53,.94),(.87,.685),(.96,.37)]):
            for j in range(n):
                angle=tau*j/n
                rad=r*(1+.098*cos(3*angle+variant)+.064*sin(4*angle+variant*.41))
                dx,dz=cos(angle)*rad,sin(angle)*rad
                v=[dx*width+y*.068,y*rise+tilt*dx-.049*dz,dz*depth]
                c=np.array([91,69,58])+(y+1)*np.array([52,44,38])
                vert(v,c)
                if row:
                    a=(row-1)*n+j
                    b=(row-1)*n+(j+1)%n
                    tris.extend([(a,b,a+n),(a+n,b,b+n)])
        for j in range(2,n):
            tris.extend([(0,j-1,j),(4*n,4*n+j,4*n+j-1)])
    elif kind=='stone':
        mass([0,.04,0],[.59,uniform(.26,.52),.4],[100,69,60],[223,176,136],6+variant%3)
    elif kind=='tree':
        base=np.array([.16,1.33,.06])
        limb(np.array([0,-.62,0]),base,.22,.14)
        for j in range(6):
            a=tau*j/6+.2+.43*variant
            v=np.array([cos(a),0,sin(a)])
            joint=base+v*uniform(.48,.9)+[0,uniform(.35,1.),0]
            tip=joint+v*uniform(.24,.71)+[0,uniform(.51,1.2),0]
            if j==0:tip=np.array([.06,4.,.06])
            tip[1]=1.33+(tip[1]-1.33)*[.78,1.26,1.][variant]
            tip[0]*=[1.35,.85,1.14][variant]
            limb(base,joint,.12,.085)
            limb(joint,tip,.086,.039)
            for k in range(12):
                offset=rng.normal(size=3)*[.49,.29,.42]
                mass(tip+offset,np.array([.84,.62,.736])*uniform(.52,1.23),
                     [60,88,57],[193,191,94] if j%2 else [206,198,85],8,.57)
                sprig(tip+offset,.61,12)
    elif kind=='bush':
        for j in range(6):
            a=tau*j/6
            size=uniform(.20,.39)
            mass([.34*cos(a),size*.74,.33*sin(a)],[size,size*1.11,size*.80],
                 [78,81,42],[174,184,74] if variant%2 else [138,166,93],5,.36)
            sprig(np.array([.34*cos(a),size*.66,.33*sin(a)]),size*1.21,12)
    elif kind=='tuft':
        for j in range(15):
            a=tau*j/15+uniform(-.34,.34)
            p=np.array([cos(a),0,sin(a)])
            w=np.array([-sin(a),0,cos(a)])*uniform(.014,.054)
            h=uniform(.20,.58)
            start=p*uniform(.035,.41)
            mid=start+p*.12+[0,h*.71,0]
            tip=mid+p*uniform(.05,.26)+[0,h*.29,0]
            root=start-[0,.18,0]
            c=[102,89,43]
            m=[167,172,75] if variant%2 else [197,169,82]
            top=[230,220,122] if j%4 else [255,208,94]
            u=vert(root-w,c)
            vert(root+w,c)
            vert(mid-w*.65,m,.28)
            vert(mid+w*.65,m,.28)
            vert(tip,top,.96)
            tris.extend([(u,u+1,u+2),(u+2,u+1,u+3),(u+2,u+3,u+4)])
    return np.array(verts),np.array(colors),np.array(tris)

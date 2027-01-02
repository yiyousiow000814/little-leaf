"""Local, immutable #740 substitutions for three Luoyu workbenches."""
import numpy as np
import zlib, math
import decor_bake as db

class Library(db.Library):
    def model(self,key):
        fresh=key not in self.index['models']
        super().model(key)
        if fresh and key=="椅_能躺的沙发":
            finish=self.index['models'][key][0]
            def load(span,dtype='<f4'):
                p,n,_=span
                return np.frombuffer(zlib.decompress(self.data[p:p+n]),dtype).reshape(-1,3).copy()
            pos,norm,index=load(finish[5]),load(finish[6]),load(finish[9],'<i4')
            assert len(index)==2100 and finish[0]=='换色'
            # Original GLB: the high end leans *toward* the sitter. Keep
            # the same cushion meshes and settle the heel into the seat.
            angle=-1.17
            c,s=math.cos(angle),math.sin(angle)
            mat=np.array([[1,0,0],[0,c,s],[0,-s,c]])
            for number,center in [(4,[0,.601,-.382]),(5,[0,.879,-.39])]:
                ids=np.unique(index[number*300:number*300+300])
                p=pos[ids]
                pos[ids]=(p-(p.min(0)+p.max(0))*.5)@mat+center
                norm[ids]=norm[ids]@mat
            # original molded plinth is six centimetres above the floor
            sole=np.unique(index[:300])
            pos[sole,1]=.28-(.28-pos[sole,1])*.28/.22
            finish[5]=self.store(pos.tobytes())
            finish[6]=self.store(norm.tobytes())

    def feather(self,case):
        faces=[]
        def tone(code):return np.array(list(bytes.fromhex(code)))/255.
        shades=[tone(s) for s in ['e8c386','fdf4d5','e6ecf0','8eb0c6','c9805b','5e809c']]
        def quad(a,b,c,d,ink,light):
            faces.extend([(a,b,c,ink,ink,light),(a,c,d,ink,light,light)])
        def ring(p,low,high,r1,r2,ink):
            q=None
            for i in range(11):
                t=i*math.pi/5
                dx=np.array([math.cos(t),0,math.sin(t)])
                edge=(p+dx*r1+[0,low,0],p+dx*r2+[0,high,0])
                if q:quad(q[0],edge[0],edge[1],q[1],ink*.91,ink)
                q=edge
        def plume(p,delta,width,edge,ink,seed):
            # Asymmetric barbs separate twice along the convex edge.
            bow=np.cross(delta,edge)
            bow*=.012/max(np.linalg.norm(bow),1e-5)
            q=None
            for j,t in enumerate([0,.285,.36,.46,.51,.522,.62,.686,.71,.73,.84,.94,1]):
                u=max(0,(t-.28)/.72)
                w=width*max(.018,math.sin(math.pi*u**.86)**.72)
                spine=.0021-.0014*t
                p0=p+delta*t+bow*(4*t*(t-1))
                pts=[p0+edge*spine*sign for sign in (-1,1)]
                for k,sign in enumerate([-1,1]):
                    notch=(j==4+seed%2 and k==seed%2) or (j==8 and k!=seed%2)
                    r=w*(.73 if k else 1.)*(.35 if notch else 1.)
                    pts.append(p0+edge*sign*(spine+r)-bow*r*.52+delta*(r*2.2))
                if q:
                    quad(q[0],q[1],pts[1],pts[0],tone('ba8751'),tone('fff2b1'))
                    if j>=2:
                        for k in range(2):
                            m=(.75+.25*u)*(.86 if k else 1.)
                            quad(q[k],q[k+2],pts[k+2],pts[k],ink*m*.95,ink*m)
                q=pts
        if case:
            for k in range(24):
                n=k//6
                x=-.51+.22*(k%6)
                p=np.array([x,.11+n*.395,0.])
                for i in range(9):
                    t=i*2.399+k*.81
                    delta=[.072*math.cos(t),.263+.054*math.sin(k*1.27+i*3.83),.054*math.sin(t)]
                    plume(p+np.array([delta[0]*.12,0,delta[2]*.22]),np.array(delta),.023,
                          np.array([math.cos(t*.26),0,math.sin(t*.26)]),shades[(k+i//4)%6],k+i)
                # Quills stand in short turned ferrules, below the hemp tie.
                ring(p,0,.082,.031,.037,tone('7a5241'))
                ring(p,.078,.089,.038,.038,tone('d4a65e'))
                ring(p,.091,.103,.039,.039,tone('c58c4d'))
        else:
            for i in range(9):
                t=i*math.pi*2/9
                radial=np.array([math.cos(t),0,math.sin(t)])
                plume([.35,.817,-.09]+radial*.024,radial*.103+[0,.26+.033*math.sin(i*2.07),0],
                      .027,np.array([math.sin(t),0,-math.cos(t)]),shades[(i*5)%6],i)
            for i,z in enumerate([.13769,.14442,.12358,.15453,.14999,.13837]):
                plume(np.array([-.089+.07*i,.745,z]),np.array([0.,.004,-.261]),.019,
                      np.array([1,0,0]),shades[(i*5)%6],i)
        a=np.asarray(faces)
        p=a[:,:3]
        norm=np.cross(p[:,2]-p[:,0],p[:,1]-p[:,0])
        norm/=np.maximum(1.e-12,np.linalg.norm(norm,axis=1))[:,None]
        data=b''.join(q.astype('<f4').tobytes() for q in
                      [p,np.repeat(norm,3,axis=0),np.concatenate([a[:,3:],np.ones((*p.shape[:2],1))],axis=2)])
        return self.store(data)

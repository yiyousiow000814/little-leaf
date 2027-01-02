"""Shared parking for a few homes in the material of the place.
 泉  = hot-spring town: dark posts, roof of thin boards held by battens and stones, mossy stone back wall, short cloths, copper hot pipe
 木台 = forest town, downhill side: plank deck on posts and beams, log posts, steep mossy shake roof, rail of upright boards"""
import numpy as np, shapely as sh
from mesh import Frame,shade
from garage import L,box,rect
def area(g,grow=0):
    l=L(g);k=len(g['地面']);W=g['一格宽'];return rect(l,-k*W/2-.2-grow,k*W/2+.2+grow,-.05,6.25+grow)
def pavilion(t,P,g):
    l=L(g);W=g['一格宽'];z=g['地面'];k=len(z);n0=-k*W/2;v1=5.7;on=g['样式']=='泉';rng=np.random.default_rng(int(abs(l.o[0]))%997)
    w=Frame(key='Timber');s=Frame(key='Stone');c=Frame(key='Copper');m=Frame(key='Linen')
    post='5a4246' if on else '6a4a34';stone=('a49a8c','b1a797','968e82');moss='7f9560'
    gz=lambda n,v:float(t._sample(t._bed,*np.array([l.q(n,v)]).T)[0])
    raw=lambda n,v:float(t._sample(P.raw,*np.array([l.q(n,v)]).T)[0])
    def rows(f,n1,n2,va,vb,lo,hi,horizontal=True):                                            # squared rubble in courses, no two the same length
        h=lo;j=0
        while h<hi-.02:
            e=min(h+.27+.05*(j%3),hi);a=n1 if horizontal else va;end=n2 if horizontal else vb;a_=a
            while a_<end-.02:
                b=min(a_+rng.uniform(.38,.8),end);b=end if end-b<.2 else b;col=shade(stone[rng.integers(3)] if rng.random()>.13 else moss,rng.uniform(.93,1.05));o=rng.uniform(0,.035)
                if horizontal:box(f,l,a_+.008,b-.008,va-o,vb,h+.006,e-.006,col)
                else:box(f,l,n1-o,n2+o,a_+.008,b-.008,h+.006,e-.006,col)
                a_=b
            h=e;j+=1
    if on:
        for i in range(k):
            a,b=n0+i*W,n0+(i+1)*W;hi=z[i];back=min(max(max(raw(n,v1+.9) for n in np.linspace(a,b,7)),hi+.5),hi+1.45);box(s,l,a,b,v1+.03,v1+.42,hi-.6,back-.02,'8c8478');rows(s,a,b,v1,v1+.3,hi-.1,back)
            box(s,l,a-.02,b+.02,v1-.06,v1+.48,back,back+.13,'bdb3a3')
            # floor: flagstones in the bays
            q=0.
            while q<v1-.02:
                e=min(q+rng.uniform(.5,.75),v1);a_=a
                while a_<b-.02:
                    r=min(a_+rng.uniform(.55,1.05),b);r=b if b-r<.3 else r;box(s,l,a_+.012,r-.012,q+.012,e-.012,hi-.12,hi+.03+rng.uniform(0,.008),shade('a79f93',rng.uniform(.9,1.06)));a_=r
                q=e
            box(s,l,a,b,0,v1,hi-.5,hi+.012,'7d776c');box(s,l,a+.5,b-.5,v1-.8,v1-.6,hi,hi+.15,'8c8478')
        for e in (n0,n0+k*W):
            zz=z[0] if e==n0 else z[-1];side=max(min(max(raw(e+(.6 if e>0 else -.6),v) for v in np.linspace(2,v1,6)),zz+1.1),zz+.45);rows(s,e-.14,e+.14,1.4,v1+.3,zz-.5,side,False);box(s,l,e-.18,e+.18,1.36,v1+.34,side,side+.11,'bdb3a3')
    else:
        dk=('9a7350','8d6847','a57d58')
        for i in range(k):
            a,b=n0+i*W,n0+(i+1)*W;hi=z[i];v=0.
            while v<v1-.01:                                                                     # planks run along the street
                e=min(v+.2,v1);box(w,l,a+.01,b-.01,v+.008,e-.008,hi-.06,hi+.03,shade(dk[rng.integers(3)],rng.uniform(.93,1.06)));v=e
            for v in (.35,2.05,3.75,v1-.25):box(w,l,a,b,v-.12,v+.12,hi-.36,hi-.06,shade(post,.92))
            for n in (a+.12,b-.12):box(w,l,n-.09,n+.09,.1,v1,hi-.62,hi-.36,shade(post,.86))
            box(w,l,a+.45,b-.45,v1-.95,v1-.72,hi+.03,hi+.24,'7c573c')                            # log the wheels stop at
        for i in range(1,k):box(w,l,n0+i*W-.06,n0+i*W+.06,-.05,v1,min(z[i-1],z[i])-.36,max(z[i-1],z[i])+.1,shade(post,.95))      # kerb beam at every step between two bays
        q=float(g.get('前面',1.7));VV=np.linspace(-q+.3,0.,10)[:-1]                                  # boards from the pavement down to the deck
        up=lambda n,v:(lambda f:float(t.road(*l.q(n,-q-.2)))*(1-f)+.17*(1-f)+(z[min(max(int((n-n0)//W),0),k-1)]+.03)*f)((v+q)/q)      # straight from the pavement's edge to the deck
        for i in range(k):
            for va,vb in zip(VV,np.r_[VV[1:],0.]):
                n1,n2=n0+i*W+.01,n0+(i+1)*W-.01;e=[(n1,va+.008),(n2,va+.008),(n2,vb-.004),(n1,vb-.004)]
                zz=[up(n,v) if v<-.1 else z[i]+.03 for n,v in e];T=[(*l.q(n,v),h) for (n,v),h in zip(e,zz)];co=shade(dk[rng.integers(3)],rng.uniform(.93,1.06));w.q(*T,co,True)
                B=[(x,y,h-.35) for x,y,h in T]
                for j in range(4):w.q(B[j-1],B[j],T[j],T[j-1],shade(post,.95))
        for i in range(k+1):                                                                    # posts to the ground, stone under each, braces
            n=n0+i*W;hi=min(z[max(i-1,0)],z[min(i,k-1)])-.6
            for v in (.35,2.95,v1-.25):
                q=min(gz(n+a,v+b) for a in(-.3,.3) for b in(-.3,.3));
                if hi-q<.15:continue
                box(s,l,n-.27,n+.27,v-.27,v+.27,q-.5,q+.22,stone[i%3]);w.rod((*l.q(n,v),q+.2),(*l.q(n,v),hi+.02),.15,post,n=8,solid=True)
                if hi-q>1.5 and i<k:
                    for d in (1,-1):
                        if 0<=i+(d<0)*-1<k:w.rod((*l.q(n,v),hi-.95),(*l.q(n+d*.95,v),hi+.02),.07,post,n=6)
            q=gz(n,v1-.25);
            if hi-q>1.7:w.rod((*l.q(n,v1-.25),q+.5),(*l.q(n,2.95),hi-.1),.07,post,n=6)
        def rail(p,q,h):                                                                        # upright boards between two rails, level
            p=np.array(p,float);q=np.array(q,float);D=np.hypot(*(q-p));K=max(1,round(D/1.6));al=abs(q[0]-p[0])>abs(q[1]-p[1])
            for j in range(K+1):x=p+(q-p)*j/K;box(w,l,x[0]-.065,x[0]+.065,x[1]-.065,x[1]+.065,h-.4,h+1.13,post)
            for lo,up in ((.16,.24),(.98,1.08)):
                a=np.minimum(p,q);b=np.maximum(p,q);box(w,l,a[0]-(0 if al else .04),b[0]+(0 if al else .04),a[1]-(.04 if al else 0),b[1]+(.04 if al else 0),h+lo,h+up,'8a6244')
            for u in np.arange(.14,D-.05,.21):
                x=p+(q-p)*u/D;r=.07;box(w,l,x[0]-(r if al else .016),x[0]+(r if al else .016),x[1]-(.016 if al else r),x[1]+(.016 if al else r),h+.12,h+1.02,shade('a07a55',rng.uniform(.92,1.05)))
        for i in range(k):rail((n0+i*W+.07,v1-.08),(n0+(i+1)*W-.07,v1-.08),z[i])
        rail((n0+.07,.45),(n0+.07,v1-.1),z[0]);rail((n0+k*W-.07,.45),(n0+k*W-.07,v1-.1),z[-1])
    # roofs: one over every one or two bays, falling to the back
    grp=[(i,min(i+2,k)) for i in range(0,k,2)] if on else [(i,i+1) for i in range(k)]
    if not on and max(z)-min(z)<.3:grp=[(0,k)]
    if on and max(z)-min(z)<.25:grp=[(0,k)]
    for i0,i1 in grp:
        a,b=n0+i0*W,n0+i1*W;h=max(z[i0:i1]);fr,bk=(h+3.0,h+2.45) if on else (h+3.25,h+2.35);ns=[a+.1]+[n0+j*W for j in range(i0+2,i1,2)]+[b-.1]
        Z=lambda v:fr+(bk-fr)*(v-.45)/(v1-.35)
        for n in ns:
            j=min(max(int((n-n0)//W),0),k-1)
            for v in (.45,v1-.05 if on else v1-.3):
                top=Z(v)-.1
                if on:box(w,l,n-.095,n+.095,v-.095,v+.095,z[j]-.02,top,post);box(s,l,n-.2,n+.2,v-.2,v+.2,z[j]-.2,z[j]+.14,stone[1])
                else:w.rod((*l.q(n,v),z[j]-.05),(*l.q(n,v),top),.125,post,n=9,solid=True)
            for d in (-1,1):
                nn=n+d*.7
                if a<nn<b:w.rod((*l.q(n,.45),fr-.95),(*l.q(nn,.45),fr-.16),.055,post,n=6)
        for v in (.45,v1-.05 if on else v1-.3):box(w,l,a-.2,b+.2,v-.09,v+.09,Z(v)-.22,Z(v)-.02,post)
        def slab(fm,n1,n2,va,vb,lo_,hi_,col):
            A=[(*l.q(n,v),Z(v)+lo_) for n,v in ((n1,va),(n2,va),(n2,vb),(n1,vb))];B=[(x,y,q-lo_+hi_) for x,y,q in A];fm.q(*B,col);fm.q(*A[::-1],col)
            for j in range(4):fm.q(A[j-1],A[j],B[j],B[j-1],col)
        for n in np.arange(a,b+.01,.62):slab(w,n-.045,n+.045,-.35,v1+.75,-.02,.1,post)
        n1,n2,va,vb=a-.35,b+.35,-.5,v1+.9;slab(w,n1,n2,va,vb,.1,.13,'8a6a52');v=vb;j=0
        while v>va+.01:                                                                         # shakes from the low edge up, every row lies on the one below
            e=max(v-(.3 if on else .24),va);x=n1+(-.12 if j%2 else 0)
            while x<n2-.01:
                wd=rng.uniform(.14,.26);u=rng.random();col=('8d8378','9b9083','7d746b') if on else ('7a6350','6b5646','87705a');co=col[rng.integers(3)]
                if u<(.10 if on else .2)*(1.6 if e>va+3 else .7):co=('8b9a68','73875a')[j%2]
                slab(w,max(x+.004,n1),min(x+wd-.004,n2),e,min(v+.05,vb),.13+.004*(j%2),.165+rng.uniform(0,.018),shade(co,rng.uniform(.93,1.07)));x+=wd
            v=e;j+=1
        if on:
            for v in (.4,2.,3.6,5.3):
                slab(w,n1,n2,v-.045,v+.045,.18,.25,'6d5a50')
                for x in np.arange(n1+.45,n2-.2,1.05):
                    r=rng.uniform(.1,.17);x_=x+rng.uniform(-.2,.2);v_=v+.12;a_=np.linspace(0,2*np.pi,7)[:-1];zt=Z(v_)+.17
                    A=[(*l.q(x_+np.cos(q)*r*1.15,v_-np.sin(q)*r),zt) for q in a_];B=[(*l.q(x_+np.cos(q)*r*.7,v_-np.sin(q)*r*.6),zt+r*.95) for q in a_];co=shade(stone[rng.integers(3)],rng.uniform(.9,1.05))
                    for q in range(6):s.q(A[q-1],A[q],B[q],B[q-1],co);s.q(A[q],A[q-1],B[q-1],B[q],co)
                    for q in range(1,5):s.tri(B[0],B[q],B[q+1],co);s.tri(B[0],B[q+1],B[q],co)
            # short cloths under the front beam, not on every bay; a hot pipe that keeps frost off the floor
            col=('d98a52','6f9f9a','efe6d6')
            for j in range(i0,i1):
                if j==i0+1:continue
                x=n0+j*W+.35
                while x<n0+(j+1)*W-.6:
                    wd=rng.uniform(.5,.62);box(m,l,x,x+wd-.03,.44,.455,fr-.22-rng.uniform(.34,.4),fr-.2,col[(j*2+int(x*2))%3],False);x+=wd
            c.rod((*l.q(a+.2,v1-.12),h+.32),(*l.q(b-.2,v1-.12),h+.32),.055,'b87a4e',n=8)
            for n in (a+.2,b-.2):c.rod((*l.q(n,v1-.12),h-.1),(*l.q(n,v1-.12),h+.34),.055,'b87a4e',n=8)
        lamp=Frame(key='PorchLight');x=(a+b)/2;box(lamp,l,x-.11,x+.11,.62,.84,Z(.7)-.62,Z(.7)-.32,'ffd58e' if on else 'f3c765',False);w.rod((*l.q(x,.73),Z(.7)-.32),(*l.q(x,.73),Z(.7)),.012,post,n=5);box(w,l,x-.14,x+.14,.59,.87,Z(.7)-.32,Z(.7)-.28,post,False)

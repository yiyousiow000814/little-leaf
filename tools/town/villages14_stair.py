"""Bamboo Lane 12989 • grade separation inside the original small front yard."""
import numpy as np


def lower_apron(t,face):
    x,y=face['门面正中']
    c,s=face['往右']
    i,j=round(x-t.bounds[0]),round(y-t.bounds[1])
    sl=np.s_[j-10:j+11,i-10:i+11]
    gy,gx=np.mgrid[sl]
    xx=gx+t.bounds[0]-x
    yy=gy+t.bounds[1]-y
    u,v=c*xx+s*yy,-s*xx+c*yy
    # No path or pavement is displaced. Only cut into the bank behind
    # the existing gate so that grass does not poke through the steps.
    near=(u>=-1.19)&(u<6.1)&(v>-.09)&(v<4.42)
    top=face['一楼地板海拔']
    for grid in (t._surface,t._bed):
        vals=grid[sl]
        vals[near]=np.minimum(vals[near],top-2.01*np.clip(np.ceil(v[near]+.6),1,4.2)-.22)


def switchback(f,t):
    x,y,z=f.at(0,4.74)
    high=-.098
    low=t.z(x,y)-z+.032
    rise=(high-low)/48
    assert .15<=rise<=.17,(high,low,rise)
    import random
    import math
    stone='b2a287'
    rng=random.Random(12989)
    dark='766456'
    wood='997549'
    def step(a,b,h,w,d):
        f.b(a,b,(h-9.84)/2,w,d,9.84+h,stone)
        f.b(a,b,h-.036,w+.008,d+.004,.072,'d4c4a5')
    def rail(a,b,h,c,d,k):
        for x,y,z in ((a,b,h),(c,d,k)):
            f.b(x,y,z+.552,.083,.083,1.104,dark)
        for z in (.26,.65,1.094):
            f.rod((a,b,h+z),(c,d,k+z),.04 if z<1 else .064,wood,n=8)
    for start,end in ((-5.2,-.69),(5.51,8.67)):
        width=end-start
        cx=(end+start)/2
        for y,h in ((1.17,-.11),(2.32,-1.91),(3.34,-4.04),(4.04,-5.87)):
            f.sub(0,0,key='Panel_560_300_10_8b8073').b(cx,y-.56,(h-9.6)/2,width,1.10,9.6+h,'bcb39f')
            f.b(cx,y,h-.11,width+.03,.19,.16,'9c906f')
            f.b(cx,y-.408,h-.028,width-.10,.718,.13,'738844')
            for j in range(int(width*4)):
                b=start+.22+j*.235
                green=rng.choice(['5a8548','6e913f','779844','8fa852'])
                scale=rng.uniform(.17,.37)
                f.ball(b,y-.14,h+.13,scale,green,ry=.88,rz=.92)
                if rng.random()>.47:
                    for k in range(rng.randint(2,7)):
                        a=b+rng.uniform(-.079,.079)
                        f.ball(a,y+.123,h-.161*k,.153-k*.009,green,ry=.79,rz=1.19)
                if rng.random()>.32:
                    f.ball(b,y-.003,h+scale+.067,.058,rng.choice(['ffea93','fffcd5']),rz=.84)
            if h>-.3:rail(start+.08,y-.022,h,end-.08,y-.022,h)
    f=f.sub(0,0,key='Panel_560_300_10_8b8073')
    step(-.015,.31,high,1.254,1.34)
    step(-.015,4.33,low,1.254,.858)
    for i in range(4):
        a,b=(.61,4.21) if i%2==0 else (4.21,.61)
        y=.472+i*1.005
        h=high-12*rise*i
        for j in range(12):
            step(a+(b-a)*(j+.5)/12,y,h-rise*(j+1),.3005,1.007)
        for k in (-.459,.459):
            for j in range(3):
                rail(a+(b-a)*j/3,y+k,h-rise*j*4,
                     a+(b-a)*(j+1)/3,y+k,h-rise*(j+1)*4)
        if i<3:
            x=4.83 if i%2==0 else -.01
            step(x,y+.502,h-rise*12,1.24,2.01)
            edge=x+(.563 if i%2==0 else -.563)
            rail(edge,y-.475,h-rise*12,edge,y+1.472,h-rise*12)
            for k in (-.475,1.472):
                rail(b,y+k,h-rise*12,edge,y+k,h-rise*12)
    rail(-.59,.021,high,-.59,.938,high)
    rail(-.59,.938,high,.591,.938,high)
    step(-.01,3.467,low,1.24,1.025)
    rail(-.59,3.018,low,-.59,4.08,low)
    for j in range(12):
        # Continue the retaining plinth into the yard under the steep bank.
        f.b(-.39+j*.504,-.17,-4.41,.499,.346,8.23,'8b8170' if j%2 else '9f8f79')

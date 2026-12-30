"""#740. Clear 4.60 m train body witnesses without moving track axes."""
import numpy as np

# Ordered IDs refer to the immutable pre-correction wire batches. Each group
# has a mast, foundation and three bands, then arm, brace, dropper and discs.
MASTS={80:0,83:36,86:24,114:48,139:48,142:24,204:24,332:36,374:24}
BRACES={44:[7],46:[67,79],80:[7],83:[43],86:[31],146:[19,31],190:[7,19],
        202:[55],204:[31],259:[31],270:[7],342:[7],369:[55],370:[7],
        410:[55],424:[43,55],47:[7,19,31,43],52:[7,19,31,55],53:[7],103:[31,43],303:[31],
        172:[31],192:[43],193:[7],407:[7,19],420:[43],432:[43,55],433:[7,19,31,43]}

def retarget(m,start,end):
    axis=end-start
    x=m[:,0].astype(float)
    length=np.linalg.norm(x)
    x-=axis*(np.dot(x,axis)/np.dot(axis,axis))
    x*=length/np.linalg.norm(x)
    z=np.cross(x,axis)
    m[:,0],m[:,1],m[:,2],m[:,3]=x,axis,z*(length/np.linalg.norm(z)),(start+end)*.5

def adjust(number,center,rods):
    group=rods.reshape(-1,4,4)[:,:3,:]
    if number in MASTS:
        i=MASTS[number]
        assert np.isclose(rods[i,12],.15896,atol=.0001)
        assert np.isclose(rods[i+8,12],.63075715)
        # Rotate the entire mast and its cantilever through 180 degrees
        # about the vertical dropper. Contact and span ends stay untouched.
        pivot=group[i+8,:,3].copy()
        for j in (0,2):
            group[i:i+8,j,:3]*=-1
            group[i:i+8,j,3]=2*pivot[j]-group[i:i+8,j,3]
    for i in BRACES.get(number,[]):
        assert np.isclose(rods[i,12],.11953843)
        m=group[i]
        # Tension tie up to the mast head replaces the low compression
        # strut. Both rail-side attachments stay on their existing members.
        high=m[:,3]+m[:,1]*.5
        mast=m[:,3]-m[:,1]*.5
        mast[1]=min(high[1]+.71,group[i-7,1,3]+3.46)
        retarget(m,mast,high)
    if number==394:
        # The neighbouring track crosses the eastern contact span at a
        # steeper grade. Taper the rise between the original support points.
        for i in range(53,58):
            assert np.isclose(rods[i,12],.09989873)
            m=group[i]
            a,b=m[:,3]-m[:,1]*.5,m[:,3]+m[:,1]*.5
            for p in (a,b):
                d=abs(p[0]+center[0]-25081.748)
                p[1]+=.32*np.clip((22.4-d)/15.,0.,1.)
            retarget(m,a,b)
    return rods

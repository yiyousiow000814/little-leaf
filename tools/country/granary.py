"""Curved seed stores. Emit radial normals before the float32 world transform."""
from math import atan2, asin, cos, sin, tau, pi, ceil
import numpy as np
from cape import write
from mesh import shade


def siding(g,side,lo,hi,tier,openings,colour):
    """Mill-yard timberwork. Cut the boards to the sill, head and gable."""
    roof=tier["屋顶"]
    top=tier["顶"]
    rise=roof['升高'] if (side in 'SN')==(roof['屋脊沿']=='v') else 0.
    count=2*ceil((hi-lo)/.56)
    pitch=(hi-lo)/count
    for i in range(count):
        a=lo+pitch*i
        b=lo+pitch*(i+1)
        tone=shade(colour,.994+.044*sin(17.11*i)+.027*cos(5.3*i))
        # Share all endpoints to prevent sub-pixel cracks when the camera
        # moves. Continue each course above and below the window.
        spans=[(.012,top)]
        for left,right,bottom,end in openings:
            if left-.017<b and right+.017>a:
                spans=[q for j,k in spans for q in [(j,min(k,bottom)),(max(j,end),k)] if q[1]-q[0]>.015]
                # Fill remaining width beside the aperture.
                for u,v in [(a,min(b,left-.017)),(max(a,right+.017),b)]:
                    if v-u>.01:g.panel((u+v)/2,-.016,bottom,v-u,end-bottom,tone)
        for j,k in spans:
            g.panel((a+b)/2,-.016,j,b-a,k-j,tone)
        if rise:
            def cap(x):
                return top+rise*2*min(x-lo,hi-x)/(hi-lo)
            g.q((a,-.016,top),(b,-.016,top),(b,-.016,cap(b)),(a,-.016,cap(a)),tone)
    g.b((lo+hi)/2,-.034,top-.04,hi-lo,.053,.137,'79644f')
    for end in [lo+.06,hi-.06]:
        g.b(end,-.022,top/2,.117,.082,top-.07,'826e5b')
    if rise:
        mid=(lo+hi)/2
        for x in [lo,hi]:
            g.rod((x,-.047,top-.073),(mid,-.047,top+rise-.073),.084,'816b52',n=8)
        g.b(mid,-.035,top+rise*.5-.041,.125,.056,rise-.102,'927960')


def applies(h):
    return (len(h['体量']) == 1 and h['体量'][0].get('圆，几条边')
            and any(p['型号'].startswith('粮食堆_') for p in h['里面'][0]['家具']))


def shape(h):
    tier = h['体量'][0]
    r = tier['范围'][2]
    assert tier['范围'] == [-r, 0, r, 2*r] and tier['顶'] == 3.2
    assert not h['里面'][0]['窗'] and h['里面'][0]['门'][0]['宽'] == 1
    return r, h['里面'][0]['房间'][0]['范围'][2] - .043


def fittings(f,h):
    """Tie the hoops into the jambs, support the eaves and store seed measures."""
    r,rin = shape(h)
    for sign in (-1,1):
        f.b(.56*sign,.276,1.009,.114,.364,2.038,'91633e')
        f.b(.568*sign,.456,1.01,.142,.06,2.02,'aa7953')
    f.b(0,.292,2.07,1.32,.38,.132,'835135')
    g=f.sub(0,r)
    for i in range(16):
        q=g.sub(a=tau*(i+.5)/16)
        q.b(0,r+.105,3.115,.096,.382,.114,'86603f')
        q.b(0,r+.297,3.115,.064,.014,.072,'b6875b')
        if i%2==0:
            q.b(0,rin-.02,2.94,.112,.12,.48,'886249')
            q.rod((0,rin-.05,2.79),(0,rin-.39,3.138),.044,'a07854',n=8)
            q.b(0,rin-.24,3.108,.12,.53,.114,'9d714d')
            q.rod((0,rin-.094,2.761),(0,rin-.078,2.761),.021,'594034',n=10)
    # A short curved shelf with the three seed measures from the household story.
    for j in range(3):
        q=g.sub(a=pi/2+.21*(j-1)-.11)
        q.b(0,rin-.15,1.435,.216*rin,.325,.057,'ab7649')
        q.b(0,rin-.032,1.332,.047,.074,.18,'765037')
        q.rod((0,rin-.068,1.262),(0,rin-.281,1.414),.024,'8d6544',n=7)
        q=q.sub(0,rin-.176,1.463)
        q.rod((0,0,0),(0,0,.172),.093,'b78246',.119,n=32)
        for z,rad in [(.022,.101),(.144,.12)]:
            q.rod((0,0,z),(0,0,z+.016),rad,'6e4830',n=32)
        q.ball(0,0,.17,.103,['ddad52','b0612e','e8c692'][j],rz=.38,n=16)
    # Two old pegs and a harvest rake. Leave the clear entrance and grain walk intact.
    q=g.sub(a=-pi/2+.29)
    q.b(0,rin-.032,1.765,.63,.073,.092,'a97850')
    for i in [-1,1]:
        q.rod((.19*i,rin-.062,1.76),(.19*i,rin-.18,1.795),.021,'835333',n=10)
    q.rod((-.04,rin-.276,.143),(.167,rin-.099,1.965),.034,'c39564',n=12)
    q.b(-.04,rin-.27,.187,.59,.078,.096,'a57442')
    for i in range(-4,5):
        x=-.04+.062*i
        q.rod((x,rin-.27,.16),(x,rin-.33,.01),.014,'a77646',.01,n=7)


def emit(fp,h,parts,box):
    r,rin=shape(h)
    tier=h['体量'][0]
    roof=tier['屋顶']
    pose=h['位置']
    cx,cz=pose['门面正中']
    a=atan2(*pose['往右'][::-1])
    origin=np.array([cx+r*sin(a),pose['一楼地板海拔'],cz-r*cos(a)])
    vertices,normals,colors=[],[],[]
    # The first angle is measured from the door. A chord exactly one metre
    # wide is omitted at both radii instead of clipping back to a full facet.
    def band(radius,y,rad2,y2,paint,kind=0,opening=False,inside=False,tilt=None):
        theta=np.linspace(0.,tau,129)
        if radius in (r,rin) and rad2==radius:
            cut=asin(.50/radius)
            # Identical edges either side of the lintel. Mismatched chords
            # on the two halves previously leaked points of daylight.
            theta=np.unique(np.r_[theta,cut,tau-cut])
            if opening:theta=theta[(theta>=cut)&(theta<=tau-cut)]
        elif opening:
            cut=asin(.50/min(radius,rad2))
            theta=np.linspace(cut,tau-cut,129)
        steps=len(theta)-1
        x=np.sin(theta-a)
        z=np.cos(theta-a)
        def ring(rad,level):
            return np.column_stack([x*rad,np.full_like(x,level),z*rad])
        idx=np.arange(steps)[:,None]+np.array([0,steps+1,1,1,steps+1,steps+2])
        if inside:idx=idx[:,::-1]
        v=np.concatenate([ring(radius,y),ring(rad2,y2)])[idx].reshape(-1,3)
        if tilt is None:
            tilt=[atan2(radius-rad2,y2-y)]*2
        n=np.concatenate([ring(cos(angle),sin(angle)) for angle in tilt])[idx].reshape(-1,3)
        rgb=list(bytes.fromhex(paint.split('#')[-1]))
        vertices.append(v+origin)
        normals.append(-n if inside else n)
        colors.append(np.broadcast_to(np.array(rgb+[kind],float)/255.,(len(v),4)))

    material=tier['墙料'][0]
    kind=1 if material.startswith('v:') else 2 if material.startswith('s:') else 0
    col=h['里面'][0]['墙色']
    for bot,top in [(-.016,2.),(2.,3.2)]:
        band(r,bot,r,top,material,kind,bot<0)
        band(rin,bot,rin,top,col,3,bot<0,True)
    band(r+.06,-1.2,r+.06,-.016,h['外面的东西'][0]['料'],2)
    band(r+.06,-.016,r-.18,-.016,'aaa294')
    band(r-.18,-.016,r-.18,.04,'aaa294',2,True)
    def hoop(rad,base,height,paint,inward=False,door=False):
        end=rad+(-.045 if inward else .045)
        band(rad,base,end,base+.012,paint,4,door,inward)
        band(end,base+.012,end,base+height-.012,paint,4,door,inward)
        band(end,base+height-.012,rad,base+height,paint,4,door,inward)
    hoop(r,2.7,.07,'714c32')
    hoop(r,3.02,.133,'654636')
    hoop(r,.045,.132,'795b45',False,True)
    hoop(rin,.005,.142,'876143',True,True)
    hoop(rin,.145,.034,'ad825c',True,True)
    hoop(rin,2.53,.076,'956a49',True)
    hoop(rin,3.026,.147,'745036',True)
    edge=r+roof['出檐']
    high=roof['升高']
    band(r-.06,3.166,edge,3.166,'735137',4)
    band(edge,3.166,edge,3.24,'956841',4)
    if roof['形']=='圆顶':
        for i in range(24):
            a0,a1=i*pi/48,(i+1)*pi/48
            band(edge*cos(a0),3.24+(high-.04)*sin(a0),max(.012,edge*cos(a1)),
                 3.24+(high-.04)*sin(a1),roof['料'],0,tilt=(a0,a1))
    else:
        for i in range(8):
            b,t=i/8,(i+1)/8
            base=3.24+(high-.04)*b
            radius=edge*(1-b)
            if i:
                band(radius,base,radius+.028,base+.011,'94623b',4)
            band(radius+(.028 if i else 0),base+(.011 if i else 0),max(.02,edge*(1-t)),
                 3.24+(high-.04)*t,roof['料'],5)
    band(.125,3.2+high-.06,.047,3.2+high+.05,'714831',4)
    band(.047,3.2+high+.05,0,3.2+high+.05,'af8052')
    pts=np.concatenate(vertices)
    parts.append([4,len(pts)//3])
    for data in (pts,np.concatenate(normals),np.concatenate(colors)):write(fp,data)
    box[:3]=np.minimum(box[:3],pts.min(0)).tolist()
    box[3:]=np.maximum(box[3:],pts.max(0)).tolist()

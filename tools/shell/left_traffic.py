'''Left traffic in map metres (+X east, +Z south). No district landmarks here.'''
import numpy as np
import shapely as sh
from shapely.ops import substring
from scipy.ndimage import gaussian_filter1d

MOTOR = {'main','street','lane','alley','rural','hw','ramp'}
SHARED_BELOW = 5.4

def line_samples(line, spacing=.16):
    n = max(3, int(np.ceil(line.length / spacing)) + 1)
    return sh.get_coordinates(sh.line_interpolate_point(line, np.linspace(0, line.length, n)))

def smooth(xy, sigma):
    # Reflect around the endpoints so connecting roads retain their nodes.
    n = int(np.ceil(sigma * 4))
    pad = np.pad(xy, ((n,n),(0,0)), mode='reflect', reflect_type='odd')
    return gaussian_filter1d(pad, sigma, axis=0)[n:-n]

def lane(axis, width, reverse=False, rounding=.85):
    if width < 2.8 or axis.length < .2:
        raise ValueError("Not a car link")
    if reverse:
        axis = sh.reverse(axis)
    xy = line_samples(axis)
    step = axis.length / (len(xy)-1)
    xy = smooth(xy, min(rounding/step,len(xy)/6))
    v = np.gradient(xy, axis=0)
    left = np.column_stack((v[:,1],-v[:,0])) / np.maximum(np.linalg.norm(v,axis=1)[:,None],1.e-8)
    # Substandard lanes are alternating-use; avoid parking the outer mirror in the verge.
    shift = width/4 if width >= SHARED_BELOW else min(.65, (width-2.6)/2)
    return sh.LineString(xy + left*shift)

def route(incoming, start, finish, outgoing=None, node=None, cut=6.):
    '''Join signed lanes with a tangent cubic. Distances are along each lane.'''
    first = incoming.project(sh.Point(start))
    if outgoing is None:
        last = incoming.project(sh.Point(finish))
        if last <= first:
            raise ValueError("Wrong lane direction")
        return line_samples(substring(incoming,first,last))
    last = outgoing.project(sh.Point(finish))
    s = incoming.project(sh.Point(node))-cut
    t = outgoing.project(sh.Point(node))+cut
    if not first < s or not t < last:
        raise ValueError("Insufficient approach to turn")
    lead = line_samples(substring(incoming,first,s))
    tail = line_samples(substring(outgoing,t,last))
    a,b = lead[-1],tail[0]
    d,e = a-lead[-2],tail[1]-b
    d,e = d/np.linalg.norm(d),e/np.linalg.norm(e)
    # Circular-arc handle length generalised to slightly unequal setbacks.
    cosine = np.clip(d@e,-1.,1.)
    if cosine < -.94:
        raise ValueError("Use a turning head")
    h = np.linalg.norm(a-b)*2/(3*(1+np.sqrt((1+cosine)/2)))
    u = np.linspace(0,1,90)[1:-1,None]
    turn = (1-u)**3*a + 3*u*(1-u)**2*(a+h*d) + 3*u*u*(1-u)*(b-h*e) + u**3*b
    return np.vstack((lead,turn,tail))

def parking(centre, origin, a, rear, sign, R, far, N=240, *, pull_away=None):
    '''Meet a directed lane tangentially given bay centre, exit angle,
    rear axle offset, nose direction (+1 out), radius and setup offset.
    Return the outward curve, forward approach and forward departure separately.
    For a nose-in exit, pull_away=(angle, radius, offset) leaves part of
    the turn to forward motion. The parking entry uses the original tangent.'''
    import math
    from math import pi
    from scipy.optimize import root
    from scipy.integrate import cumulative_trapezoid
    def unit(t):
        return np.stack([np.cos(t),np.sin(t)],axis=-1)
    o=origin+unit(a)*rear*sign
    # Allow a small outward setup within the same half of the lane.
    def at(d,offset=far):
        d=np.clip(d,.26,centre.length-.26)
        p=centre.interpolate(d)
        t=np.subtract(centre.interpolate(d+.25).coords[0],centre.interpolate(d-.25).coords[0])
        b=math.atan2(t[1],t[0])
        return np.array(p.coords[0])+offset*unit(b+pi/2),b
    def pull_out(angle,radius,offset):
        # Integrate the rear axle twice. At the stop the car keeps its
        # heading but switches both steering lock and direction of travel.
        def turn(start,change,r,reverse):
            lead,trail=(.8,.67) if reverse else (.34,.76)
            initial=0. if reverse else .32
            s=np.linspace(0,abs(change)*r+.5*(lead*(1-initial)+trail),N)
            k=np.minimum(1,np.minimum(initial+(1-initial)*s/lead,(s[-1]-s)/trail))
            t=cumulative_trapezoid(k,s,initial=0)
            t=start+change*t/t[-1]
            xy=cumulative_trapezoid(unit(t),s,axis=0,initial=0)
            return np.column_stack((-xy if reverse else xy,t))
        def arcs(d):
            target,b=at(d,offset)
            total=math.remainder(b-(a+pi),2*pi)
            remaining=math.copysign(angle,total)
            back=turn(a+pi,total-remaining,R,True)
            forward=turn(back[-1,2],remaining,radius,False)
            return back,forward,target
        def residual(z):
            back,forward,target=arcs(z[0])
            return o+z[1]*unit(a)+back[-1,:2]+forward[-1,:2]-target
        solution=root(residual,[centre.project(sh.Point(o))-R+radius*angle,1.])
        d,run=solution.x
        if not solution.success or run<.02 or d<.26 or d+4.26>centre.length:
            raise ValueError("Not enough room for a two-part parking exit")
        back,forward,_=arcs(d)
        back[:,:2]+=o+run*unit(a)
        forward[:,:2]+=back[-1,:2]
        t=np.linspace(0,run,max(3,int(50*run)),endpoint=False)
        back=np.vstack([np.column_stack((o+t[:,None]*unit(a),t*0+a+pi)),back])
        # Ease steering into the real bend, including across short map
        # segments. Integrate the smoothed headings to avoid side slip.
        extra=np.array([np.r_[*at(s,offset)] for s in np.linspace(d,d+4,121)[1:]])
        s=np.r_[0.,np.linalg.norm(np.diff(np.vstack([forward,extra])[:,:2],axis=0),axis=1).cumsum()]
        angles=np.unwrap(np.r_[forward[:,2],extra[:,2]])
        u=np.linspace(0,s[-1],1+int(s[-1]*80))
        theta=np.interp(u,s,angles)
        weight=np.clip((u-.42)/.65,0.,1.)
        theta+=weight*(gaussian_filter1d(theta,.17/(u[1]-u[0]),mode='reflect')-theta)
        xy=forward[0,:2]+cumulative_trapezoid(unit(theta),u,axis=0,initial=0)
        return back,np.column_stack((xy,theta))
    if pull_away is not None:
        if sign>0:raise ValueError("Pull-away is only for nose-in parking")
        back,forward=pull_out(*pull_away)
        return back,None,forward
    def arc(d):
        target,b=at(d)
        angle=(b-a+(pi if sign<0 else 0)+pi)%(2*pi)-pi
        pad=.8
        u=np.linspace(0,abs(angle)*R+pad,N)
        c=np.minimum(1,np.minimum(u,u[-1]-u)/pad)
        theta=cumulative_trapezoid(c,u,initial=0)
        theta*=angle/theta[-1]
        q=cumulative_trapezoid(unit(theta+a),u,axis=0,initial=0)
        return q,theta,target
    def residual(z):
        q,theta,target=arc(z[0])
        return o+z[1]*unit(a)+q[-1]-target
    solution=root(residual,[centre.project(sh.Point(o))+sign*(R+.4),1.])
    d,run=solution.x
    if not solution.success or run<.02:raise ValueError("No tangent for parking bay")
    q,theta,target=arc(d)
    t=np.linspace(0,run,max(3,int(50*run)),endpoint=False)
    # d is where the car is parallel to its own lane. End the bay curve
    # there. Only forward travel may use the adjacent lane extensions.
    path=np.vstack([o+t[:,None]*unit(a),o+run*unit(a)+q])
    angles=np.r_[np.zeros_like(t)+a,theta+a]
    manoeuvre=np.column_stack([path,np.unwrap(angles)+(pi if sign<0 else 0)])
    def road(start,end):
        if d+start < .26 or d+end > centre.length-.26:
            raise ValueError("Not enough lane for bay approach or departure")
        stations=np.linspace(d+start,d+end,1+int(np.ceil((end-start)*30)))
        points=np.array([np.r_[*at(s)] for s in stations])
        angle=np.unwrap(points[:,2])
        tangent=angle[-1] if end==0 else angle[0]
        points[:,2]=angle+2*pi*round((manoeuvre[-1,2]-tangent)/(2*pi))
        return points
    return manoeuvre,road(-4.0 if sign>0 else -3.2,0),road(0,3.2 if sign>0 else 5.7)

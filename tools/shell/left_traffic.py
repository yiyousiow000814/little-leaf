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

def parking(centre, origin, a, rear, sign, R, far, N=240):
    '''Meet a directed lane tangentially given bay centre, exit angle,
    rear axle offset, nose direction (+1 out), radius and setup offset.
    Returns an outward path and the in-lane portion before/after shifting.'''
    import math
    from math import pi
    from scipy.optimize import root
    from scipy.integrate import cumulative_trapezoid
    def unit(t):
        return np.stack([np.cos(t),np.sin(t)],axis=-1)
    o=origin+unit(a)*rear*sign
    # Allow a small outward setup within the same half of the lane.
    def at(d):
        d=np.clip(d,.26,centre.length-.26)
        p=centre.interpolate(d)
        t=np.subtract(centre.interpolate(d+.25).coords[0],centre.interpolate(d-.25).coords[0])
        b=math.atan2(t[1],t[0])
        return np.array(p.coords[0])+far*unit(b+pi/2),b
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
    if d<4 or d>centre.length-4:raise ValueError("Bay too close to the end of a lane")
    q,theta,target=arc(d)
    t=np.linspace(0,run,max(3,int(50*run)),endpoint=False)
    exit=np.linspace(0,3.2,91)[1:]
    def trace(stations):
        t=np.array([np.r_[*at(s)] for s in stations])
        t[:,2]=np.unwrap(t[:,2])
        return t
    tail=trace(d+sign*exit)
    path=np.vstack([o+t[:,None]*unit(a),o+run*unit(a)+q,tail[:,:2]])
    angles=np.r_[np.zeros_like(t)+a,theta+a,tail[:,2]+(pi if sign<0 else 0)]
    manoeuvre=np.column_stack([path,np.unwrap(angles)+(pi if sign<0 else 0)])
    stop=d+sign*exit[-1]
    extra=trace(stop+np.linspace(-3.99,0,121) if sign>0 else stop+np.linspace(0,5.7,171))
    extra[:,2]+=2*pi*round((manoeuvre[-1,2]-extra[0,2])/(2*pi))
    return manoeuvre,extra

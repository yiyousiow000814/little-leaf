"""Everyday items in the second canopy group. Furniture stays in the supplied GLBs."""
from math import cos, hypot, pi, sin, tau

from mesh import shade


def curved_handle(f, points, radius, color):
    last = None
    for j, (x,y,z) in enumerate(points):
        a = points[max(0,j-1)]
        b = points[min(len(points)-1,j+1)]
        dx, dz = b[0]-a[0], b[2]-a[2]
        norm = hypot(dx,dz)
        ring = [(x+radius*dz*cos(t)/norm, y+radius*sin(t), z-radius*dx*cos(t)/norm)
                for t in (tau*k/12 for k in range(12))]
        if last:
            for k in range(12):
                f.q(last[k-1], last[k], ring[k], ring[k-1], color)
        last = ring


def umbrella(f, cloth):
    # The toe rests on the boards. The crook leans against the inside
    # of the wall, clear of the door and the worktable.
    def shaft(z):
        return 0, -.207*z, z

    f.rod(shaft(.003), shaft(.895), .011, '784627', n=12)
    f.rod(shaft(.002), shaft(.077), .012, '523b2b', .014, n=12)
    curve = [(.054*(1-cos(a)), -.207*.895-.025*sin(a), .895+.064*sin(a))
             for a in (pi*j/14 for j in range(15))]
    curve.append((.108, -.207*.895, .857))
    curved_handle(f, curve, .014, '98613d')
    f.ball(*curve[-1], .014, '98613d')
    # Gather the fabric with a narrow binding. Widen each panel at its hem.
    last = None
    for z, r, ripple in ((.072,.013,0), (.362,.048,.004), (.451,.041,0),
                         (.473,.041,0), (.547,.059,.009), (.684,.074,.013)):
        ring = []
        for j in range(40):
            a = tau*j/40
            radius = r+ripple*sin(8*a)
            ring.append((radius*cos(a), -.207*z+radius*sin(a),
                         z+.207*radius*sin(a)+(.017*cos(8*a) if z>.68 else 0)))
        if last:
            for j in range(40):
                color = '60432b' if z==.473 else shade(cloth, .9+.08*cos(tau*j/5))
                f.q(last[j-1], last[j], ring[j], ring[j-1], color)
        last = ring
    for j in range(40):
        f.tri(last[j-1], last[j], shaft(.64), shade(cloth, .61))


def cup(f):
    # A thin rolled lip and a continuous inner surface, without painted marks.
    profile = ((.033,0), (.039,.006), (.045,.067), (.047,.082), (.046,.086),
               (.042,.086), (.041,.081), (.036,.013), (.032,.01))
    def point(j, r, z):
        return r*cos(j*tau/32), r*sin(j*tau/32), z
    for j in range(32):
        for k, (a,b) in enumerate(zip(profile,profile[1:])):
            f.q(point(j,*a), point(j+1,*a), point(j+1,*b), point(j,*b),
                '729674' if k<3 else 'e1c594')
        f.tri(point(j,*profile[-1]), point(j+1,*profile[-1]), (0,0,.01), 'd6bc85')
    handle = [(.041+.03*sin(a), 0, .046+.026*cos(a)) for a in (pi*j/13 for j in range(14))]
    curved_handle(f, handle, .005, '729674')


def build(p):
    if p.id == 1052:
        umbrella(p.at(0, (.213,.22689,.001,0)), p.home['叶子颜色']['五种'][2])
    elif p.id == 1074:
        # 矮藤柜 top at 0.795 m. The GLB already has two vessels near its sides.
        cup(p.at(0, (1.176,.311,.795,-.31)))

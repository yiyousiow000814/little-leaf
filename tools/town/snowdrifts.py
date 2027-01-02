"""Wind-deposited snow on the sheltered side of snowy parking walls.

Render skin only. The survey, retaining wall, collision and wheel planes stay
independent. Coordinates are in map metres, elevation in the third component.
"""
from math import ceil
import numpy as np
import shapely as sh
from shapely.affinity import rotate
import streets
from bay_walls import THICK, SNOW
from town_traffic import CARS, HEAVY


def _clearance(t):
    obstacles = []
    for p,g in t._rows('小物件'):
        k = p['kind']
        if k in CARS or k in HEAVY or k.startswith('coach'):
            l,w = (CARS.get(k) or HEAVY.get(k) or HEAVY['coach_r'])[:2]
            x,y = g.x,g.y
            a,b = .5*l*p.get('scale',1)+.19,.5*w*p.get('scale',1)+.18
            obstacles.append(rotate(sh.box(x-a,y-b,x+a,y+b),p.get('angle',0.),use_radians=True))
        elif k in ('entry','dropw','dropk','drive'):
            obstacles.append(g.buffer(1.6))
    for p,g in t._rows('房子'):
        if p.get('door'):
            obstacles.append(sh.Point(p['door']).buffer(1.45))
    obstacles.extend(g for p,g in t.paves)
    return sh.STRtree(obstacles)


def _strip(xy,z,tint,toe=None):
    mesh = np.dstack((xy,z))
    a,b,c,d = mesh[:-1,:-1],mesh[1:,:-1],mesh[1:,1:],mesh[:-1,1:]
    tris = np.stack((a,b,c,a,c,d),2).reshape(-1,3,3)
    u,v = tris[:,1,:2]-tris[:,0,:2],tris[:,2,:2]-tris[:,0,:2]
    area = u[:,0]*v[:,1]-u[:,1]*v[:,0]
    tris[area<0] = tris[area<0,::-1]
    good = np.abs(area)>.000001
    if not good.any():
        return 0
    # Cool reflected skylight on slopes, softly brighten the rounded crest.
    slope = np.cross(tris[:,1]-tris[:,0],tris[:,2]-tris[:,0])
    slope /= np.maximum(np.linalg.norm(slope,axis=1,keepdims=True),1.e-8)
    edge = np.maximum(0.,1.-slope[:,2])**.65
    tint = np.array(streets.rgb(tint),dtype=float) - edge[:,None]*[93,65,24]
    if toe is not None:
        # Snow meets the compacted apron in a shallow, shaded hollow.
        contact = np.exp(-((.5*(toe[1:]+toe[:-1])-.82)/.127)**2)
        tint -= np.tile(np.repeat(contact,2),len(xy)-1)[:,None]*[21,15,8]
    streets._geometry('SnowDrift',tris[good],tint[good])
    return int(good.sum())


def _fade(v):
    u = np.clip(v,0.,1.)
    return u*u*(3.-2.*u)


def build(t,P,D):
    if D.name not in SNOW:
        return 0
    clear = _clearance(t)
    panels = [p for p in P.wall_sections if not p[6]]
    # Use actual changes of direction, not post positions, as snow traps.
    joins = {}
    for q,m,h,lo,rail,bench,trail,tier,cut in panels:
        tangent = q[1]-q[0]
        tangent /= np.linalg.norm(tangent)
        for v in q:
            joins.setdefault((*v,tier),[]).append(tangent)
    points = [key[:2] for key,axes in joins.items() if len(axes)>1 and axes[0]@axes[1]<.68]
    corners = sh.STRtree(sh.points(np.asarray(points).reshape(-1,2)))
    count = 0
    for q,m,h,lo,rail,bench,trail,tier,cut in panels:
        length = np.linalg.norm(q[1]-q[0])
        if length<.08:
            continue
        n = max(2,ceil(length/.21))
        u = np.linspace(0,1,n+1)
        weights = np.column_stack((1-u,u))
        rim = weights@q
        # At the ends of a wall melt back to the underlying cap and floor.
        fade = np.ones_like(u)
        for i,L in enumerate((u,1-u)):
            if len(joins[(*q[i],tier)])<2:
                fade *= _fade(L*length/.73)
        # World-space irregularity remains continuous between adjacent panels.
        x,y = rim.T
        wind = .52+.22*np.sin(.81*x-.29*y)+.18*np.sin(.32*y+.11*x)+.08*np.sin(2.7*y+1.8*x)
        direction = weights@m
        lid = np.array([-.054,-.019,.064,.18,.287,.327])
        xy = rim[:,None,:]+lid[None,:,None]*direction[:,None,:]
        depth = (.074+.146*wind+.045*np.exp(-np.minimum(u,1-u)*length*5))*fade
        z = (weights@h)[:,None] + depth[:,None]*np.array([0,.58,.93,1,.63,0])-.012
        count += _strip(xy,z,'f3f7fc')
        if rail:
            # Wet snow catches in broken runs on the upward lip of timber.
            cross = (q[1]-q[0])[::-1]*[1,-1]/length
            run = rim[:,None,:]+.14*direction[:,None,:]+cross*np.array(
                [-.046,-.027,0.,.029,.046])[None,:,None]
            amount = _fade((wind-.21)/.46)*_fade(np.minimum(u,1-u)*length/.22)
            top = (weights@h)[:,None]+1.11+amount[:,None]*[.0,.077,.115,.076,.0]
            count += _strip(run,top,'eff4fa')
        if not cut:
            continue
        wall = weights@h
        if tier:
            ground = weights@lo+.062
        else:
            ground = P.at(*(rim-.025*direction).T)+.012
            if not np.isfinite(ground).all():
                continue
        if (wall-ground).max()<.16:
            continue
        at = sh.points(rim)
        trap = np.zeros_like(x)
        if len(corners):
            dist = sh.distance(at,corners.geometries[corners.nearest(at)])
            trap = np.exp(-(dist/1.68)**2)
        # One rounded bank runs into both sides of each inner corner.
        scallop = .14*np.sin(x*2.1+y*.84)+.082*np.cos(x*.94-y*1.75)+.044*np.sin(x*4.2+y*3.16)
        width = (.41+.94*wind+1.24*trap+scallop)*fade
        if tier:
            width = np.minimum(1.36,width)
        if len(clear) and not tier:
            gap = sh.distance(at,clear.geometries[clear.nearest(at)])
            width = np.minimum(width,np.maximum(gap-.025,0.)/np.maximum(1.,np.linalg.norm(direction,axis=1)))
        width = np.maximum(.026,width)
        rise = np.minimum(.8*(wall-ground),(.19+.40*wind+.63*trap+.53*scallop)*fade)
        rise = np.clip(rise,0.,width*.69)
        # Ease a short distance under the wall and below the apron at the toe.
        v = np.array([0.,.10,.23,.39,.53,.62,.70,.78,.86,.93,1.])
        distance = width[:,None]*v-.014
        xy = rim[:,None,:]-distance[:,:,None]*direction[:,None,:]
        if not tier:
            # Trim at the actual pad around concave bends and narrow ramps.
            inside = P.at(*xy.reshape(-1,2).T).reshape(xy.shape[:-1])
            valid = np.isfinite(inside)&(np.abs(inside-ground[:,None])<.24)
            ground = np.where(valid,inside+.012,ground[:,None])
            # A section can run off the pad near a turn. Melt just the
            # outer part of its profile into the pad, never drop the crest.
            limit = np.min(np.where(valid[:,1:],1.,v[None,1:]),axis=1)
            limit = np.min(limit[None,:]+np.abs(u[:,None]-u[None,:])*length*.39,axis=1)
            rise *= _fade(limit/.45)
        else:
            ground = ground[:,None]
        shape = v[None,:] ** (1.15+.17*np.sin(x*.64+y*.37))[:,None]
        lee = .5+.5*np.cos(1.73*x+.93*y+.5*np.sin(y*2.))
        curl = np.exp(-((v[None,:]-.65)/.14)**2)*lee[:,None]
        z = ground + rise[:,None]*(1.-_fade(shape)+.114*curl)-.018
        if not tier:
            z = ground-.018 + (z-ground+.018)*_fade((limit[:,None]-v[None,:])/.29)
        count += _strip(xy,z,'e7effa',v)
    return count

"""Final cross sections for town streets, in map metres. Run before parking."""
import json

import numpy as np
from scipy.ndimage import gaussian_filter, distance_transform_edt, maximum_filter

STREETS = {'street', 'lane', 'main', 'rural', 'hw', 'ramp'}


def _segments(t, lines):
    """Short, bounded runs so that a highway crossing the map needs no large meshgrid."""
    for row in lines:
        a = np.asarray(row['线形'], float)
        if len(a) < 2:
            continue
        r = .5 * row['宽'] + row['人行道宽']
        a[:, :2] -= t.bounds[:2]
        d = np.r_[0., np.cumsum(np.linalg.norm(np.diff(a[:, :2], axis=0), axis=1))]
        pieces = row['分段'] or [{'起': 0, '止': d[-1], '位置': '地面'}]
        for piece in pieces:
            fixed = piece['位置'] != '地面'
            if not fixed and row['种类'] not in STREETS:
                continue
            lo = max(0., piece['起'])
            hi = d[-1] if piece is pieces[-1] else min(piece['止'], d[-1])
            if hi <= lo:
                continue
            cuts = np.unique(np.r_[lo, d[(lo < d) & (d < hi)], np.arange(lo, hi, 14.), hi])
            p = np.column_stack([np.interp(cuts, d, c) for c in a.T])
            for u, v in zip(p, p[1:]):
                if np.dot(v[:2]-u[:2], v[:2]-u[:2]) > 1e-10:
                    yield (*u, *v, r, fixed)


def _profile(t, lines):
    """Project grid points onto actual survey segments. Width breaks ties on streets."""
    shape = t._size
    priority = np.full(shape, -np.inf, 'f')
    height = np.zeros(shape, 'f')
    margin = np.full(shape, 12., 'f')
    lock = np.zeros(shape, bool)
    segments = np.array(list(_segments(t, lines)))
    for k in range(0, len(segments), 192):
        x, y, z, u, v, h, r, fixed = segments[k:k+256].T
        reach = r + 9.
        left = np.maximum(0, np.ceil(np.minimum(x, u)-reach)).astype(int)
        top = np.maximum(0, np.ceil(np.minimum(y, v)-reach)).astype(int)
        w = np.maximum(0, np.minimum(np.floor(np.maximum(x, u)+reach)+1, shape[1])-left).astype(int)
        b = np.maximum(0, np.minimum(np.floor(np.maximum(y, v)+reach)+1, shape[0])-top).astype(int)
        size = b*w
        i = np.repeat(np.arange(len(x)), size)
        pos = np.arange(len(i)) - (np.cumsum(size)-size)[i]
        xx, yy = left[i] + pos % w[i], top[i] + pos // w[i]
        dx, dy = (u-x)[i], (v-y)[i]
        along = np.clip(((xx-x[i])*dx+(yy-y[i])*dy)/(dx*dx+dy*dy), 0., 1.)
        edge = np.hypot(xx-x[i]-dx*along, yy-y[i]-dy*along) - r[i]
        protect = (fixed[i] > 0) & (edge <= 3.2)
        lock[yy[protect], xx[protect]] = True
        # A verge never owns a paved street. Same-width streets meet on the bisector.
        score = (np.where(edge <= 0., r[i]*100., 0.) - edge).astype('f')
        active = (edge < 9.) & (fixed[i] == 0) & (score > priority[yy, xx])
        if not active.any():
            continue
        at = yy[active], xx[active]
        np.maximum.at(priority, at, score[active])
        best = active & (score == priority[yy, xx])
        at = yy[best], xx[best]
        height[at] = z[i[best]] + (h-z)[i[best]]*along[best]
        margin[at] = edge[best]
    return height, margin, lock


def _join(grade, active):
    """Ease conflicting surveys at forks using only street samples.

    Seed links beside the discontinuity, then share the necessary elevation
    change over the adjoining street. Leave independently built decks alone.
    """
    seed = np.zeros_like(active)
    for a,area,m in ((grade,active,seed),(grade.T,active.T,seed.T)):
        m[:,:-1] |= area[:,:-1]&area[:,1:]&(np.abs(np.diff(a,axis=1))>.31)
    if not seed.any():
        return
    free = active & maximum_filter(seed, 17)
    links = []
    for a, area in ((grade,free),(grade.T,free.T)):
        j,i=np.nonzero(area[:,:-1]&area[:,1:])
        links.append((a,j,i,i+1))
    for _ in range(50):
        changed = False
        for a,j,i,k in links:
            diff=a[j,k]-a[j,i]
            hits=np.abs(diff)>.203
            if hits.any():
                changed = True
                move=(diff[hits]-np.clip(diff[hits],-.198,.198))*.47
                a[j[hits],i[hits]]+=move
                a[j[hits],k[hits]]-=move
        if not changed:
            break


def apply(t, D):
    """Fit all motor streets after the foundation cuts, without filling waterways."""
    rows = json.loads((D/'地图/道路高度.json').read_bytes())['道路']
    if not any(p['种类'] in STREETS for p in rows):
        return 0
    height, margin, lock = _profile(t, rows)
    for crossing in t._rail.get('铁路和道路交叉', []):
        if '平交' in crossing['方式']:
            x, y = np.subtract([crossing['x'], crossing['y']], t.bounds[:2])
            yy, xx = np.ogrid[:t._size[0], :t._size[1]]
            lock |= (yy-y)**2 + (xx-x)**2 <= 16.
    # Normalise the blur on street data alone, so no house pad or hillside
    # contributes even at a turn. Keep surveyed decks and tunnel approaches.
    # Where the actual sidewalk returns extend past the nominal width, the
    # drop back to terrain starts at the outside of the return, not its centre.
    paving = t._mask((g, 1) for p, g in t.paves if p['material'] != '步道红砖') > 0
    edge = np.minimum(margin, distance_transform_edt(~paving)) if paving.any() else margin
    active = (edge < 3.2) & ~lock & (margin < 9.)
    weight = gaussian_filter(active.astype('f'), 1.45)
    datum = gaussian_filter(height * active, 1.45) / np.maximum(.001, weight)
    central = datum.copy()
    _join(datum, active)
    # Keep the wide carriageway fixed when easing a steep side street.
    datum += t._fade(margin, -3.1, -.4) * (central-datum)
    # Taper the approach to protected decks without mixing in the hillside.
    taper = 1.-t._fade(distance_transform_edt(~lock),0.,5.) if lock.any() else 1.
    k = taper * t._fade(edge, 1.4, 3.2) * t._fade(margin, 4.5, 8.) * active
    t._road += k * (datum - t._road)
    walk = t._mask((g, 1) for p, g in t.paves if p['material'] == '人行道石板') > 0
    paved = t._mask((g, 1) for _, g in t.paves) > 0
    protected = [(g, 1) for _, g in t._rows('房子')]
    protected.extend((g.buffer(2.8), 1) for _, g in t._rows('铁路'))
    protected.extend((g, 1) for p, g in t._rows('地块') if p['kind'] in ('platform','water','pier','deck'))
    protected.append((t.wet, 1))
    if hasattr(t, 'sea'):
        protected.append((t.sea, 1))
    fill = (k > 0) & (t._mask(protected) == 0)
    t._bed += (t._road - .11 - t._bed) * k * fill
    t._surface[fill & ~paved] = t._bed[fill & ~paved]
    on = paved & (k > 0)
    t._surface[on] = t._road[on] + .12 * walk[on]
    return int(on.sum())

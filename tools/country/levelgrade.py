"""Forest West Highway graded approach at the Hengguan railway crossing."""
import json
from pathlib import Path

import numpy as np

if __package__:
    from .rails import read_routes
else:
    from rails import read_routes


def configure(D):
    global centre, tangent, road
    area = Path(D)/'城外/全图'
    table = json.loads((area/'铁路高度.json').read_bytes())['铁路和道路交叉']
    record = next(c for c in table if c['公路']=='西线公路' and c['铁路']=='横贯线'
                  and '平交' in c['方式'] and abs(c['x']-3988.7)<1.)
    xy = record['x'], record['y']
    line = min((r for r in read_routes(area) if r.name == record['铁路']),
               key=lambda r: np.linalg.norm(r.sample([r.dist(xy)])[0,:2]-xy))
    s = line.dist(xy)
    a, centre, b = line.sample([s-.5,s,s+.5])
    tangent = (b-a)/np.linalg.norm((b-a)[:2])
    # Centreline of the straight 12 m highway on this approach.
    road = np.array([.9839,-.1782])
    road /= np.linalg.norm(road)
    return centre[:2] + np.arange(-35.,36.,2.)[:,None]*road


def profile(x, y):
    dx, dy = x-centre[0], y-centre[1]
    u = dx*road[0] + dy*road[1]
    v = dy*road[0] - dx*road[1]
    rail = centre[2] + (dx*tangent[0]+dy*tangent[1])*tangent[2]
    # The existing pavement follows two different grades, emerging roughly
    # 4 m below rail level on the west and 2 m below it on the east.
    old = np.where(u>=0,76.209+.097*u,76.072+.108*u)
    slope = np.where(u>=0,.034,.228)
    deck = rail-.056 - np.maximum(0.,np.abs(u)-5.)*slope
    blend = np.clip((35.-np.abs(u))/8.,0.,1.)
    return v, old, deck, blend


def grade(x,y,original):
    v, old, deck, blend = profile(x,y)
    lateral = np.clip((16.-np.abs(v))/7.5,0.,1.)
    weight = blend*lateral*lateral*(3.-2.*lateral)
    return original + (deck-.18-original)*weight

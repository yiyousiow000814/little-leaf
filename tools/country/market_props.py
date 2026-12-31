"""Recover the original produce cart and small front-room fixtures.
Local coordinates are relative to each door, outward positive.
"""
import math
from pathlib import Path
import sys

sys.path[:0] = ['tools/wheat', 'tools/shell']
import mesh
from shops import produce_cart, OAK, WOOD, BRASS, IRON, LINEN


def tackle(f):
    # The counter and rod stand occupy the left side. Keep the path to
    # the back room and the door sweep free along the right.
    for x in (-.41, .41):
        for y in (-.22, .22):
            f.b(x, y, .39, .064, .064, .78, WOOD)
        f.b(x, 0, .24, .078, .51, .063, OAK)
    f.b(0, 0, .24, .84, .053, .06, WOOD)
    for i in range(4):
        f.b(0, (i-1.5)*.153, .78, 1.04, .151, .06, mesh.shade(OAK, 1+.04*(i%3)), True)
    f.b(0, 0, .823, .94, .51, .024, '34575a')
    for i in range(7):
        f.b((i-3)*.156, 0, .859, .011, .514, .066, OAK)
    for j in range(4):
        f.b(0, (j-1.5)*.17, .857, .944, .012, .071, OAK)
    for i in range(6):
        for j in range(3):
            g = f.sub((i-2.5)*.156, (j-1)*.17, .84, .33*math.sin(i*9+j))
            if i==1:
                for n in range(j+1):
                    g.ball(.033*(n-1), 0, .015, .014, 'bc492d', 1, 1.8, 8)
                    g.rod((.033*(n-1),0,.03), (.033*(n-1),0,.055), .005, LINEN)
            elif (i+j)%5:
                for n in range(1+j%2):
                    x=.039*n-.025
                    radius=.014+i*.0017
                    g.rod((x,-.048,0),(x,.017,0),.0035,BRASS)
                    for a,b in zip(range(8),range(1,9)):
                        def end(k):
                            return (x+radius*(1-math.cos(k*math.pi/8)),.017+radius*math.sin(k*math.pi/8),0)
                        g.rod(end(a),end(b),.0035,BRASS)
    for s in (-1,1):
        f.rod((-.15,.277,.819),(-.01,.277+.016*s,.819),.005,IRON)


def save(name):
    target=Path('game/terrain/places')/(name+'.bin')
    with target.open('wb') as stream:
        mesh.write_geometry(stream,{})
    mesh.groups.clear()
    mesh.collision.clear()


if __name__=='__main__':
    produce_cart(mesh.Frame(7404.84675,8596.97070,70.34,2.57306108).sub(2.46,1.21,.103,-.045))
    save('produce11059')
    tackle(mesh.Frame(-.37,-1.83))
    save('tackle5252')

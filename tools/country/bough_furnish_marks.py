"""Bake #740 treehouse daily objects in each house's door-local frame.

Run with no arguments to update data. A letter (a..f) is a validation-only
run for a single block, e.g. python -B tools/country/bough_furnish_marks.py a
"""
import csv
import io
import json
import math
import subprocess
import sys
import zlib
from importlib import import_module

import numpy as np

from bough_furnish import ROOT, OUT

sys.path.insert(0, str(ROOT / 'tools/shell'))
import mesh

SOURCE = 'cd169154f:docs/design/world/codex/精灵森林/古树/屋子/房子/'
DOCS = ROOT / 'docs/design/godot3d/homes/furnish16'
# One daily object at most, nothing is inferred from the resident's backstory.
OBJECTS = {
    1016:'桌上陶杯', 1027:'炉上煮锅', 1052:'门边收伞', 1074:'柜上杯子',
    1107:'桌上茶杯', 1128:'石臼', 1141:'合上的书', 1151:'茶壶',
    1210:'柜台茶叶碗', 1205:'交换菜篮', 1031:'火塘水锅', 1024:'餐桌木碗',
}


class Frame(mesh.Frame):
    """Carry analytic normals for rounded clay, berries, textiles and turned wood."""
    normals = {}

    def sub(self, x, y, z=0, a=0, key=None):
        return Frame(*self.at(x,y,z), self.a+a, key or self.key)

    def ball(self, x, y, h, r, col, ry=1, rz=1, n=6):
        size = r*max(1,ry,rz)
        if size<.022 or min(ry,rz)<=0.:
            super().ball(x,y,h,r,col,ry,rz,n)
            return
        rings = 6 if size<.065 else 8
        n = max(n,10 if size<.065 else 14)
        start = len(mesh.groups[self.key])
        prev = None
        for j in range(rings+1):
            a = math.pi*(j/rings-.5)
            ring = [(x+r*math.cos(t*math.tau/n)*math.cos(a),
                     y+r*ry*math.sin(t*math.tau/n)*math.cos(a),h+r*rz*math.sin(a)) for t in range(n)]
            if prev:
                for t in range(n):
                    if j>1:
                        self.tri(prev[t-1],prev[t],ring[t],col)
                    if j<rings:
                        self.tri(prev[t-1],ring[t],ring[t-1],col)
            prev = ring
        v = np.asarray(mesh.groups[self.key][start:])[:,:3,:] - self.at(x,y,h)
        q = np.array([[self.c,-self.s,0.],[self.s,self.c,0.],[0.,0.,1.]])
        slope = v @ q @ np.diag([1.,1./(ry*ry),1./(rz*rz)]) @ q.T
        unit = slope / np.maximum(np.linalg.norm(slope,axis=2,keepdims=True),1.e-12)
        self.normals.setdefault(self.key,[]).append((start,unit[:,:,[0,2,1]]))


def homes():
    for group in ('住家', '店', '公共屋子'):
        data = json.loads(subprocess.check_output(['git','show', SOURCE+group+'.json'], cwd=ROOT))
        for home in data:
            i = home['编号']
            if 1001 <= i <= 1010:
                continue
            letter = 'e' if group == '店' else 'f' if group == '公共屋子' else (
                'a' if i<=1050 else 'b' if i<=1090 else 'c' if i<=1125 else 'd')
            yield letter, home


def frame(item, base=0):
    return Frame(*item['心'], base, math.radians(item['朝']-90))


class Plan:
    def __init__(self, home):
        self.home = home
        self.id = home['编号']
        self.anchor = None

    def at(self, index, site, dx=0, dy=0, dz=0, a=0):
        assert self.anchor is None and self.id in OBJECTS
        if isinstance(site,str):
            assert site.startswith('item:')
            item,base = next((item,level['底']) for level in self.home['里面']
                             for room in level['房间'] for item in room['家具']
                             if item['东西']==site[5:])
            f = frame(item,base)
        else:
            f = Frame(*site)
        f = f.sub(dx,dy,dz,a)
        self.anchor = (index,f)
        return f

def surface(key,triangles):
    values = np.asarray(triangles, np.float32)
    verts = values[:,:3,[0,2,1]]
    normal = np.cross(verts[:,2]-verts[:,0],verts[:,1]-verts[:,0])
    length = np.linalg.norm(normal,axis=1)
    assert np.isfinite(values).all()
    ok = length > 1e-9
    verts = verts[ok]
    assert len(verts) and np.max(np.abs(verts))<25
    normal = np.repeat((normal / np.maximum(length[:,None],1.e-12))[:,None],3,axis=1)
    for start, normals in Frame.normals.get(key,[]):
        normal[start:start+len(normals)] = normals
    normal = normal[ok]
    # Share normals around the thrown rims. Preserve sharp corners, turned
    # lips and the boundary between a vessel and its liquid surface.
    normals = normal.reshape(-1,3)
    if key == 'extra':
        groups = {}
        for j,pt in enumerate(verts.reshape(-1,3).round(6)):
            groups.setdefault(tuple(pt),[]).append(j)
        for members in groups.values():
            if len(members)<2:
                continue
            src = normals[members]
            smooth = ((src @ src.T)>.80) @ src
            normals[members] = smooth / np.maximum(np.linalg.norm(smooth,axis=1,keepdims=True),1e-9)
    colors = np.column_stack([values[ok,3],np.full(len(verts),255.)])/255.
    return (verts.astype('<f4').tobytes()+normal.astype('<f4').tobytes()+
            np.repeat(colors,3,axis=0).astype('<f4').tobytes()), len(verts)


def main():
    subset = sys.argv[1:]
    bank = io.BytesIO()
    labels = io.StringIO()
    writer = csv.writer(labels,lineterminator='\n')
    writer.writerow(['group','house','name','item','u','v','z','triangles'])
    links = {}
    total = count = 0
    for letter,h in homes():
        if subset and letter not in subset:
            continue
        plan = Plan(h)
        maker = import_module('bough_furnish_'+letter)
        mesh.groups.clear()
        Frame.normals.clear()
        mesh.collision.clear()
        maker.build(plan)
        records = []
        for key,triangles in sorted(mesh.groups.items()):
            if not triangles:
                continue
            raw,n = surface(key,triangles)
            packed = zlib.compress(raw,6)
            records.append([key,bank.tell(),len(packed),len(raw),n])
            total += n
            bank.write(packed)
        count += 1
        if plan.id not in OBJECTS:
            assert not records and plan.anchor is None
            continue
        assert len(records)==1 and records[0][0]=='extra'
        links[str(plan.id)] = records
        _,f = plan.anchor
        writer.writerow([letter,plan.id,h['名字'] or '',OBJECTS[plan.id],
                         round(f.x,5),round(f.y,5),round(f.h,5),records[0][4]])
    print('houses',count,'items',len(links),'triangles',total,'bytes',bank.tell())
    if not subset:
        assert set(map(int,links))==set(OBJECTS) and count==166
        DOCS.mkdir(parents=True,exist_ok=True)
        (DOCS/'marks.csv').write_bytes(labels.getvalue().encode('utf8'))
        (OUT/'furnish_marks.json').write_bytes(json.dumps(links,separators=(',',':')).encode())
        (OUT/'furnish_marks.bin').write_bytes(bank.getvalue())


if __name__ == '__main__':
    main()

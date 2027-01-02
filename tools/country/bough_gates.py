"""Bake surveyed branches into one independently streamed record per passage."""
import json
import struct
import subprocess
import zlib
from pathlib import Path

import numpy as np

SOURCE = "e3ac664ec3fbb3d96a22d63b2249e707f51d8e19:docs/design/world/codex/精灵森林/古树/屋子/树冠里/叶门.json"
TARGET = Path("game/terrain/elder")


def unit(p):
    return p / np.maximum(1e-8, np.linalg.norm(p, axis=-1, keepdims=True))


def sample(line, s):
    """Local Catmull-Rom interpolation through every surveyed knot."""
    u = s * (len(line)-1)
    j = np.minimum(len(line)-2, u.astype(int))
    a, b, c, d = [line[np.clip(j+i, 0, len(line)-1)] for i in (-1, 0, 1, 2)]
    t = (u-j)[:,None]
    return b + .5*t*(c-a + t*(2*a-5*b+4*c-d + t*(3*(b-c)+d-a)))


def bake(gate):
    rng = np.random.default_rng(gate["号"]*373)
    leaves, wood, joints, fibers = [], [], [], []
    movements = [[0,0,0,0]]
    cursor = 0

    def branch(p, radius, tip, family, weight, sides=5):
        nonlocal cursor
        t = np.linspace(0,1,(len(p)-1)*2+1)
        line = sample(p,t)
        axis = unit(np.gradient(line,axis=0))
        ref = np.eye(3)[np.argmin(np.abs(axis[0]))]
        a = unit(np.cross(axis,ref))
        b = np.cross(axis,a)
        theta = np.arange(sides)*np.pi*2/sides
        outward = a[:,None]*np.cos(theta)[:,None]+b[:,None]*np.sin(theta)[:,None]
        scale = radius*(1-t)+tip*t + radius*.23*np.exp(-19*t)
        v = line[:,None]+outward*scale[:,None,None]
        attr = np.broadcast_to(np.stack((np.full_like(t,family),weight(t,line)),1)[:,None],(*v.shape[:2],2))
        wood.append(np.concatenate([v,outward,attr],2).reshape(-1,8))
        i = np.arange(len(t)*sides).reshape(-1,sides)[:-1]+cursor
        j = np.roll(i,-1,axis=1)
        joints.append(np.stack([i,j,i+sides,j,j+sides,i+sides],-1).reshape(-1))
        cursor += len(t)*sides

    def foliage(pos, direction, sizes, family, bend):
        n = len(pos)
        d = unit(direction)
        side = unit(np.cross(d,rng.normal(size=(n,3))*.31+[0,1,0]))
        up = np.cross(side,d)
        basis = np.stack([d,up,side],2)*sizes[:,None,None]
        xf = np.concatenate([basis,pos[:,:,None]],2).reshape(n,12)
        choice = rng.random(n)
        shape = np.where(choice<.08,3,np.where(choice<.26,2,np.where(choice<.65,1,0)))
        shade = np.clip(rng.uniform(.2,.85)+rng.normal(0,.12,n),.02,.99)
        shade[rng.random(n)<.025] += 1.
        shape[rng.random(n)<.015] += 4
        custom = np.column_stack([np.full(n,family),bend,shade,shape+rng.uniform(.05,.95,n)])
        leaves.append(np.column_stack([xf,custom]))

    static = lambda t,line: t*0
    for row in gate["母枝"]:
        branch(np.array(row["线"])[:,[0,2,1]],row["根粗"],row["梢粗"],0,static,9)
    hanging = []
    for row in gate["细枝"]+gate["藤"]:
        p = np.array(row["线"])[:,[0,2,1]]
        vine = "粗" in row
        r = row.get("粗",row.get("根粗"))
        if "接在" in row:
            family = fibers[row["接在"]]
            scale = row["接处"]**2
            if scale < .2:
                # The offshoot follows max(t²,.2), while its parent's node
                # can move less. A supple collar bridges that difference.
                branch(np.stack([p[0]-.017*unit(p[1]-p[0]),p[0]+.02*unit(p[1]-p[0])]),
                       r*1.15,r,family,lambda t,_: scale+(.2-scale)*t)
            def weight(t,line):
                return np.full_like(t,max(.2,scale))
        else:
            family = len(movements)
            movements.append([p[-1,2],row["v范围"],row["边"]*row["让多少"],int(vine)])
            if vine or row.get("垂下"):
                hanging.append(p[0])
                def weight(t,line):
                    return np.clip((p[0,1]-line[:,1])/(p[0,1]-1.2),0,1)**1.5
            else:
                def weight(t,line):
                    return t*t
        fibers.append(family)
        branch(p,r,r*(.63 if vine else .2),family,weight)
        spacing = .06/row["叶密"] if vine else .04
        size = np.linalg.norm(np.diff(p,axis=0),axis=1).sum()
        n = max(2,round(size*.85/spacing))
        t = np.linspace(rng.uniform(.10,.19),1,n)
        t[:-1] += rng.uniform(-.21,.21,n-1)*.8/n
        pos = sample(p,t)
        axes = unit(np.gradient(pos,axis=0))
        angle = rng.uniform(0,np.pi*2)+np.arange(n)*3.033
        lateral = np.stack([np.cos(angle),.37*np.sin(angle*1.7),np.sin(angle)],axis=1)
        lengths = np.clip(row["叶长"]*(1.23-.46*t)*rng.uniform(.82,1.2,n),.09,.28)
        foliage(pos,axes*.68+lateral+rng.normal(0,.23,pos.shape),lengths,family,weight(t,pos))
    # A living overhead bough, with each pendant attached by a tapered spur.
    root = np.array(hanging)
    hw = gate["路宽"]*.5
    y = root[:,1].max()+.11
    top = np.array([[-hw-2.2,y-.85,.32],[-hw-.4,y,.1],[.23,y+.12,-.09],
                    [hw+.36,y-.2,.04],[hw+2.2,y-.65,-.15]])
    branch(top,.15,.065,0,static,9)
    for end in root:
        t = np.clip((end[0]/(hw+.4))*.25+.5,.02,.98)
        base = sample(top,np.array([t]))[0]
        branch(np.stack([base,(end+base)*.5+[.09,.04,.07],end]),.037,.015,0,static)
    # Fan sprays along short stems and leave open sky between the sprays.
    anchors = np.vstack([top]+[np.array(r["线"])[:,[0,2,1]] for r in gate["母枝"]])
    for q in gate["两边不动的叶团"]:
        n = q["叶数"]
        center = np.array(q["心"])[[0,2,1]]
        radii = np.array(q["半径"])[[0,2,1]]
        m = max(4,n//9)
        rays = unit(rng.normal(size=(m,3)))
        a = center-radii*[.28*np.sign(center[0]),-.14,0]
        root = anchors[np.linalg.norm(anchors-a,axis=1).argmin()]
        if np.linalg.norm(root-a) > .06:
            branch(np.stack([root,(root+a)*.5+[0,.12,.13],a]),.055,.018,0,static)
        anchors = np.vstack([anchors,a])
        ends = center+rays*radii*rng.uniform(.65,1.14,(m,1))
        for b in ends:
            branch(np.stack([a,b]),.013,.004,0,static,3)
        ids = np.arange(n)%m
        pos = a+(ends[ids]-a)*np.sqrt(rng.random((n,1)))
        foliage(pos,rays[ids]+rng.normal(0,.59,(n,3)),rng.uniform(.13,.27,n),0,np.zeros(n))
    info = [*gate["心"],gate["路面高"],gate["朝"],gate["路宽"],gate["厚"],
            gate["种"]=="藤",movements]
    bark = np.concatenate(wood).astype("<f4")
    parts = [bark[:,:3],bark[:,3:6],bark[:,6:],np.concatenate(joints).astype("<i4"),
             np.concatenate(leaves).astype("<f4")]
    raw = b''.join(struct.pack("<I",p.nbytes)+p.tobytes() for p in parts)
    return info,raw,parts[-1].shape[0]


if __name__=="__main__":
    source = json.loads(subprocess.check_output(["git","show",SOURCE]))
    assert [d["号"] for d in source]==list(range(1,53))
    sections = []
    with (TARGET/"leaf_gates.bin").open("wb") as fp:
        for gate in source:
            row,raw,n = bake(gate)
            chunk = zlib.compress(raw,2)
            assert len(row[-1])<=80
            sections.append(row+[fp.tell(),len(chunk),len(raw),n])
            fp.write(chunk)
            print(gate["号"],n,len(chunk),flush=True)
    (TARGET/"leaf_gates.json").write_text(json.dumps(sections,separators=(',',':'))+'\n',encoding='utf8')

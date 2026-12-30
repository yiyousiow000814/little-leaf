"""Bake seams AFTER opening the doors in one supervised section.
Use street_records.gd with a single key to collect the complete resolved rows.
"""
from pathlib import Path
import json
import sys
import struct
import zlib
import subprocess
import numpy as np
from shapely.geometry import box, Point
from shapely.ops import unary_union
from station_finish import attrs

HERE = Path("game/terrain/hand")
REF = "f26bba9460cd2b59f3e03df3bc123d21b6a07e30"


def design(name):
    return json.loads(subprocess.check_output(
        ["git","-c","gc.auto=0","show",REF+":docs/design/world/codex/"+name]))


def foundation(a, floor, fitting):
    """Return fieldstone around annexes, stopped short of the door rebate."""
    width, depth = a["宽"], a["深"]
    half = width/2
    pos = a["位置"]
    x,z = pos["门面正中"]
    basis = np.array([pos["往右"],pos["往屋里"]],float)
    basis /= np.linalg.norm(basis,axis=1)[:,None]
    outline = unary_union([box(-half,0,half,depth)]+
                          [box(*p["范围"]) for p in a["旁边的块"]])
    # The corner turn is a mitre made by the footprint offset.
    shell = outline.buffer(.042,join_style=2).exterior
    for door in a["外观"]["门"]:
        if door.get("层",1)!=1:continue
        u,r=door["中"],door["宽"]/2+.065
        if door["面"] in ("S","N"):
            v=0 if door["面"]=="S" else depth
            shell=shell.difference(box(u-r,v-.18,u+r,v+.18))
        else:
            side=half if door["面"]=="E" else -half
            shell=shell.difference(box(side-.18,u-r,side+.18,u+r))
    top=a["外观"]["石脚"]["高"]
    faces=[]
    def quad(a,b,c,d):
        faces.extend((a,b,c,c,d,a))
    def vertex(p,h):
        px,pz=p@basis+[x,z]
        return (px,h+floor,pz)
    # A worked upper edge. Each length and return comes from the local
    # measurements in the fitting, including clearance under the sills.
    sizes, profile, base, caplimit=fitting
    count=0
    for line in getattr(shell,"geoms",[shell]):
        coords=np.array(line.coords)
        for p,q in zip(coords,coords[1:]):
            length=np.linalg.norm(q-p)
            axis=(q-p)/length
            inward=np.array([axis[1],-axis[0]])
            if not outline.contains(Point((p+q)*.5+inward*.044)):inward=-inward
            A=p
            span=0
            while span<length-.0001:
                prev=span
                span+=sizes[count%len(sizes)]
                if length-span<.18:span=length
                B=p+axis*span
                height=top+profile[count%len(profile)]
                if min(A[1],B[1])<.2:height=min(height,caplimit)
                lip=.012
                U=A+axis*.002
                V=B-axis*.002
                # Overlapping internal end faces are avoided. Highest
                # course has small open joints backed by continuous lime.
                quad(vertex(A,base),vertex(B,base),vertex(B,height-.06),vertex(A,height-.06))
                cross=[(.004,height-.095),(-.018,height-.074),(-.018,height-lip),(-.005,height),(.049,height)]
                for (r,h),(s,k) in zip(cross,cross[1:]):
                    quad(vertex(U+inward*r,h),vertex(V+inward*r,h),vertex(V+inward*s,k),vertex(U+inward*s,k))
                for end in (U,V):
                    for k in range(1,4):
                        faces.extend(vertex(end+inward*r,h) for r,h in (cross[0],cross[k],cross[k+1]))
                if prev==0 or span==length:
                    for end in ([A] if prev==0 else [])+([B] if span==length else []):
                        quad(vertex(end,base),vertex(end+inward*.052,base),vertex(end+inward*.052,height-.06),vertex(end,height-.06))
                count+=1
                A=B
    data=np.asarray(faces).reshape(-1,3,3)
    normal=np.cross(data[:,1]-data[:,0], data[:,2]-data[:,0])
    normal/=np.maximum(np.linalg.norm(normal,axis=1,keepdims=True),1e-8)
    color=a["外观"]["石脚"]["料"].split("#")[-1][:6]
    dye=[k/255 for k in bytes.fromhex(color)]+[1.]
    return [data.reshape(-1,3),np.repeat(normal,3,axis=0),np.tile(dye,(len(faces),1))]


def bake(name,folder,locations,fittings, courses=None):
    book=json.loads((HERE/"streets.json").read_bytes())[name]
    rows={a["编号"]:a for source in locations for a in design(source)}
    stream=bytearray()
    index={}
    for key,(house,kind) in book["rows"].items():
        a=rows[house]
        floor=book["levels"][str(house)]
        vals=np.fromfile(folder/(key+".raw"),"<f4")
        count=len(vals)//10
        p,n,c=np.split(vals,[3*count,6*count])
        p,n,c=p.reshape(-1,3),n.reshape(-1,3),c.reshape(-1,4)
        extra=0
        data=b""
        if (kind=="Stone" and fittings.get(house) and not courses) or (
                name=="luoyu" and kind.endswith("_8b857b")):
            if name=="luoyu":
                add=plinth(a,floor,POCKETS[house])
            else:
                add=foundation(a,floor,fittings[house])
            extra=len(add[0])
            data=b"".join(t.astype("<f4").tobytes() for t in add)
            p,n,c=[np.vstack([t,o]) for t,o in zip([p,n,c],add)]
        x,z=a["位置"]["门面正中"]
        rel=p.astype(float)-[x,floor,z]
        local=rel.reshape(-1,3,3)
        face="Roofs" if kind.startswith("Panel_260") else "Stone" if kind.startswith("Panel_") else kind
        q=attrs(face,local,n.astype(float).reshape(-1,3,3),c).reshape(-1,10)
        k={"Walls":0,"Stone":2,"Timber":3,"Roofs":5}[face]
        if kind=="Walls" and "捡" in a["外观"]["层"][0].get("料",""):k=1
        if k==3:
            q[:,:2]+=np.mod(q[:,2:3]*[31.2,42.6],1.)
        q[:,:2]/=[2.6,2.6,3.2,1.6,2.6,3.6][k]
        q[:,2]=k
        q[:,3]=rel[:,1]+.025
        if name=="mai" and kind=="Timber":
            # Keep turned metal, water, straw and rubber out of the grain.
            if house in (11091,11096):
                q[-5044*3:-1324*3,2]=6
                q[-1112*3:,2]=6
            if house in (11094,11097,11099):
                end,i,j={11094:(2424,1188,2352),11097:(2672,1320,2592),11099:(2548,1254,2472)}[house]
                q[(i-end)*3:(j-end)*3,2]=6
        if kind=="Walls":
            # Keeps the exposed trim around the window reveals smooth.
            dye=c[:,:3].reshape(-1,3,3).mean(1)
            trim=(np.max(dye,axis=1)<.81)|(dye[:,2]>.844)
            if k==1:trim=(np.max(dye,axis=1)<.66)|(dye[:,2]>.67)
            q[np.repeat(trim,3),2]=4
        if extra and name=="mai":
            q[count:,2]=1
            # Keep adjacent rocks on the same course at a corner.
            right=np.array(a["位置"]["往右"])
            inside=np.array(a["位置"]["往屋里"])
            q[count:,0]=rel[count:,[0,2]]@(right+inside)/2.6
            q[count:,1]=rel[count:,1]/2.6
        if courses:
            courses(q[:count],a,kind,rel[:count],n[:count],c[:count],fittings[house])
            if extra:q[count:,2]=11
        assert np.isfinite(q).all()
        data+=b"".join(q[:,l:r].astype("<f4").tobytes() for l,r in ((0,2),(2,4),(4,7),(7,10)))
        enc=zlib.compress(data,8)
        index[key]=[len(stream),len(enc),count,len(data),extra]
        stream.extend(enc)
    header=json.dumps(index,separators=(",",":")).encode()
    (HERE/(name+".bin")).write_bytes(struct.pack("<I",len(header))+header+stream)
    print(name,len(index),len(stream))


# 首段由东北弯道朝田口。给每个转角独立排石，米。
MAI={
 # 种子户门挨右翼，第一块转角短，避过矮窗。
 11091:([.23,.32,.38,.31,.25,.35],[.019,.033,-.02,.014,-.04,.006],-.21,.816),
 # 长凳后留一整皮靠背石，后屋仅三厘米差，减少尖角碎缝。
 11092:([.4,.29,.34,.28,.31,.38],[.006,.018,.01,-.02,-.032,-.01],-.18,.812),
 # 凳后腰线比隔壁低十厘米，门侧层石收到坡脚。
 11093:([.28,.34,.29,.35,.39,.24],[-.033,.002,.024,.031,.005,-.012],-.23,.737),
 # 外墙狭窄且挂雨桶，门框窄侧由大石收口。
 11094:([.37,.24,.32,.38,.29,.27],[.023,.006,-.025,-.038,.019,.032],-.22,.821),
 # 整面露石，压顶收细，避免石脚上方再出现水平灰泥带。
 11095:([.35,.39,.24,.32,.33,.36],[.006,-.032,.01,.025,.04,.019],-.26,.819),
 # 大面宽且石脚最高，降帽避开窗台。
 11096:([.31,.29,.38,.23,.34,.37],[-.04,-.031,-.004,-.024,-.03,-.021],-.24,.887),
 # 西头桶靠左窗，收边不顶花箱。
 11097:([.39,.34,.29,.35,.24,.34],[-.029,-.004,.019,-.011,-.045,-.016],-.245,.799),
 # 门边六厘米的翼屋回折不堆两道压石。
 11098:([.25,.29,.33,.35,.37,.26],[.015,.029,-.014,-.02,.025,.032],-.19,.817),
 # 后厨伸出，保持正面长墙和后门转角同皮。
 11099:([.36,.34,.31,.38,.27,.33,.30],[.022,-.023,-.031,-.016,.002,.017,.008],-.195,.824),
}

# 20 号路。顺街排石起点与落灰面。横向原点落在洞口旁或第一道
# 转角，不让伸进门洞的接缝把整块门槛割开。
LUOYU={
    # u of bonded joint, bed height, wall-facing return around the wing
    12309:(-.837,.35,0.),    # recessed left door, low window on the right
    12313:(1.756,.35,0.),    # start on the right reveal opposite the hedge
    12310:(-2.19,.35,.67),   # outward stair and the return onto the side room
    12314:(-.59,.35,0.),     # stop the upper block at the left edge of the landing
    12311:(.55,.35,3.25),    # side entry, long corner facing the hedge
    12315:(-2.54,.35,1.02),  # join at western wing, align with stool wall
    12312:(-1.05,.35,0.),    # inside riser, keep the lower sill whole
    12316:(-.49,.35,0.),     # narrow step below the orchard window
}



# Returns measured at the actual facing (wall has a 60 mm projecting foot).
# Each tuple is a left stop, right stop, depth, base, and a local bond.
POCKETS={
 12309:[(-6.11,-1.85,-.060,-.25,.57),(-.85,6.11,-.060,-.25,.61)],
 12310:[(-4.36,-2.18,-.060,-.55,.54),(-1.18,4.36,-.060,-.55,.61),
        (-7.668,-4.365,.614,-.55,.62)],
 12311:[(-7.21,-.47,-.060,-.25,.61),(.53,7.21,-.060,-.25,.60)],
 12312:[(-5.61,-2.04,-.060,-.25,.59),(-1.04,5.61,-.060,-.25,.60)],
 12313:[(-5.96,.77,-.060,-.55,.61),(1.77,5.96,-.060,-.25,.60)],
 12314:[(-6.61,-.56,-.060,-.55,.60),(.44,6.61,-.060,-.55,.61)],
 12315:[(-5.16,-2.52,-.060,-.85,.66),(-1.52,5.16,-.060,-.85,.61),
        (-9.21,-5.165,.956,-.55,.58)],
 12316:[(-5.11,-.47,-.060,-.55,.58),(.53,5.11,-.060,-.55,.57)],
}


def plinth(a,floor,runs):
    # Back of every joint is original structural stone. No overlapping skins.
    faces=[]
    for left,right,depth,bottom,pitch in runs:
        width=right-left
        n=round(width/pitch)
        for row in range(round((.35-bottom)/.3)):
            top=.35-row*.30-.015
            y=top-.27
            cuts=np.linspace(left,right,n+1)
            if row%2:cuts=np.r_[left,(cuts[:-1]+cuts[1:])*.5,right]
            for x1,x2 in zip(cuts,cuts[1:]):
                def ring(bevel,out):
                    l=x1+.015+bevel
                    r=x2-.015-bevel
                    z=depth-out
                    return ((l,y+bevel,z),(l,top-bevel,z),(r,top-bevel,z),(r,y+bevel,z))
                back=ring(0.,-.003)
                mid=ring(.006,.009)
                edge=ring(.024,.013)
                faces.extend([edge[j] for j in (0,1,2,2,3,0)])
                for a0,b0 in [(back,mid),(mid,edge)]:
                    for j in range(4):
                        faces.extend([a0[j-1],a0[j],b0[j],b0[j],b0[j-1],a0[j-1]])
    t=np.array(faces).reshape((-1,3,3))
    pos=a['位置']
    t[:,:,[0,2]]=t[:,:,[0,2]]@np.array([pos['往右'],pos['往屋里']])+pos['门面正中']
    t[:,:,1]+=floor
    normal=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0])
    normal/=np.linalg.norm(normal,axis=1,keepdims=True)
    return t.reshape(-1,3),normal.repeat(3,axis=0),np.tile([183/255,176/255,162/255,1.],(len(faces),1))


def pond(q,a,kind,rel,n,color,bond):
    pos=a['位置']
    right=np.array(pos['往右'])
    inside=np.array(pos['往屋里'])
    u,v=rel[:,[0,2]]@right,rel[:,[0,2]]@inside
    h=rel[:,1]
    if kind=='Walls':
        # Lime over stone. Continue at a return instead of resetting the UV.
        q[:,0]=(u+v-bond[2])/2.6
        q[:,1]=h/2.6
        q[:,2]=7
    if kind.startswith('Panel_600'):
        step=kind.endswith('948e81')
        # Use the physical bond pitch and joint colour in 材料.json.
        q[:,0]=(u+v-bond[0]-bond[2])/.6
        q[:,1]=(h-bond[1])/.3
        top=np.abs(n[:,1])>.8
        q[top,0]=(u[top]-a['外观']['门'][0]['中'])/.60+.5
        q[top,1]=(v[top]+.015)/.30
        q[:,2]=9 if step else 8
    if kind.startswith('Panel_260'):
        # Face tangent from attrs follows each clipped hip.
        q[:,0]*=3.6/.26
        q[:,1]*=3.6/.30
        q[:,2]=10
    if kind=='Timber':
        q[:,2]=3


if __name__=="__main__":
    folder=Path(sys.argv[1])
    name=folder.name.removeprefix("raw")
    if name=="mai":
        bake(name,folder,["麦丘村/房子设计/房子/麦丘.json"],MAI)
    elif name=="luoyu":
        bake(name,folder,["落羽村/房子/落羽村.json"],LUOYU,pond)
    else:
        raise ValueError(name)

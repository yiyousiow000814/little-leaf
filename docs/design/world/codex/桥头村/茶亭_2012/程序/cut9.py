# 整层的地板、天花板、踢脚线按房间切开；外壳名字加 _房号。每件东西归哪间写进 RG
from regs9 import *
import bmesh
OWNP=('墙_','地_','顶','踢脚','楼梯','栏杆');RG={}
def slim(me):pass
def cutr(me,rects,nm):
    out=bmesh.new()
    for a,b,c,d in rects:
        q=bmesh.new();q.from_mesh(me)
        for co,no in(((a-.061,0,0),(-1,0,0)),((c+.061,0,0),(1,0,0)),((0,b-.061,0),(0,-1,0)),((0,d+.061,0),(0,1,0))):bmesh.ops.bisect_plane(q,geom=q.verts[:]+q.edges[:]+q.faces[:],plane_co=co,plane_no=no,clear_outer=True)
        m=bpy.data.meshes.new('t');q.to_mesh(m);q.free();out.from_mesh(m);bpy.data.meshes.remove(m)
    n=bpy.data.meshes.new(nm);out.to_mesh(n);out.free()
    for m in me.materials:n.materials.append(m)
    return n if len(n.polygons) else None
def shrink(L):       # 同一间里几块拼起来的，重叠的 6 厘米不要重复：往共用的那边不扩
    return L
new=[];WR={}
def face(me,ax,sg):       # 墙的正面要朝屋里，不然游戏里当成背光，变灰紫
    n=sum((p.normal[1 if ax=='y' else 0]*p.area for p in me.polygons))
    if n*sg<0:me.flip_normals();return 1
    return 0
fl=0
for i,w in enumerate(WALLS):
    for k in list(IT):
        if k.split('_')[:2]==['墙',str(i)]:fl+=face(IT[k],w[0],w[4])
print('翻正的墙',fl)
for i,(ax,a,p,q,sg) in enumerate(WALLS):m=(p+q)/2;WR[f'墙_{i}']=where(RID,*((m,a+sg*.05) if ax=='y' else (a+sg*.05,m)))
if RID=='T9':
    for i in STAIR:WR[f'墙_{i}']='L'
for k,o in PL:
    if k.startswith(('地_木板','顶','踢脚')):
        for r,L in REG[RID].items():
            me=cutr(IT[k],L,f'{k}_{RID}{r}') if not k.startswith('踢脚') else None
            if k.startswith('踢脚'):          # 一段一段的，看中心
                b=bmesh.new();b.from_mesh(IT[k]);b.faces.ensure_lookup_table();seen=set();kill=[]
                for f in b.faces:
                    if f.index in seen:continue
                    st=[f];C=[];seen.add(f.index)
                    while st:
                        g=st.pop();C.append(g)
                        for e in g.edges:
                            for h in e.link_faces:
                                if h.index not in seen:seen.add(h.index);st.append(h)
                    P=[v.co for g in C for v in g.verts];u=(min(p_.x for p_ in P)+max(p_.x for p_ in P))/2;v=(min(p_.y for p_ in P)+max(p_.y for p_ in P))/2
                    if where(RID,u,v)!=r:kill+=C
                bmesh.ops.delete(b,geom=kill,context='FACES');me=bpy.data.meshes.new('t');b.to_mesh(me);b.free();[me.materials.append(m) for m in IT[k].materials]
            if me is None or not len(me.polygons):continue
            n=f'{k.split("_")[0] if not k.startswith("地") else "地_木板"}_{RID}{r}';me.name=n;IT[n]=me;x=bpy.data.objects.new(n,me);COL.objects.link(x);x.matrix_world=o.matrix_world.copy();new.append((n,x));RG[x.name]=r
        bpy.data.objects.remove(o)
    else:
        L=o.matrix_world.to_translation();B_=[o.matrix_world@Vector(c) for c in o.bound_box];u=sum(c.x for c in B_)/8;v=sum(c.y for c in B_)/8
        r=WR[k] if k in WR else 'S' if k.startswith('楼梯') else where(RID,u,v)
        if k.startswith(OWNP) and k!='地_木壳电视':
            n=f'{k.split("_oak")[0]}_{RID}{r}'
            if n not in IT:IT[n]=IT[k]
            k=n
        new.append((k,o));RG[o.name]=r
PL[:]=new;use_={k for k,_ in PL}
for k in list(IT):
    if k not in use_:IT.pop(k)
bpy.context.view_layer.update();import collections;print('归房间',collections.Counter(RG.values()))

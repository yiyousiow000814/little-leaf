# 一扇窗往外开着：由 town.py 里画窗的那一行叫
def putopen(obs,tf):
    # 右边那一扇窗往外开着：整扇的零件绕右边的合页转
    import bmesh
    W=[q for q in E0['窗'] if q['面']=='S' and abs(q['中']-CFG['开着的窗'][0])<.01][0];w2=W['宽']/2;hh=W['高'];a=CFG['开着的窗'][1];nn=0
    for o in obs:
        c=o.copy();c.hide_render=False;sc.collection.objects.link(c);c.matrix_world=tf@o.matrix_world
        if o.name.startswith(('win_room','win_cur')):continue
        c.data=o.data.copy();b=bmesh.new();b.from_mesh(c.data);bmesh.ops.remove_doubles(b,verts=b.verts,dist=1e-5);seen=set()
        for v in b.verts:
            if v in seen:continue
            st=[v];I=[];seen.add(v)
            while st:
                q=st.pop();I.append(q)
                for e in q.link_edges:
                    r=e.other_vert(q)
                    if r not in seen:seen.add(r);st.append(r)
            P=np.array([(o.matrix_world@q.co)[:] for q in I]);lo,hi=P.min(0),P.max(0)
            if os.environ.get('WDBG'):print('WIN',o.name,len(I),lo.round(3),hi.round(3))
            if lo[0]>-.03 and hi[0]<w2+.001 and lo[2]>.005 and hi[2]<hh*.68 and lo[1]>.02:
                nn+=1;hx,hy=w2-.055,.113;R_=M.Rotation(-a,4,'Z');iv=o.matrix_world.inverted()
                for q in I:g=o.matrix_world@q.co-V((hx,hy,0));q.co=iv@((R_@g)+V((hx,hy,0)))
        b.to_mesh(c.data);b.free()
    print('开着的窗扇零件',nn)

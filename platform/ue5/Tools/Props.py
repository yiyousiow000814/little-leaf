from pathlib import Path
from math import sin,cos,pi
def make(box,ell,tube,cap,disc,set_part):
    cream='fff3d0';gold='edbd68';pine='42675d';light='fff6db'
    # Operating props have local origins at their hinge, foot or contact point.
    set_part('pouch')
    ell('4c8660',(0,0,.075),(.094,.081,.091),n=24)
    disc('386446',0,0,.129,.034,.052,.071)
    disc('e3b253',0,0,.133,.061,.019)
    for d in (-1,1):
        ell(gold,(.083*d,0,.077),(.014,.027,.031))
        ell(cream,(.095*d,0,.077),(.005,.012,.015))
    # Clerk fountain pen, with the grip at local zero and nib angled toward the book.
    set_part('ledgerPen')
    tube('37584b',(0,0,-.143),(0,0,.084),.018,.022)
    for z in (-.125,.062,.073):
        disc(gold,0,0,z,.022,.008)
    tube('b9833c',(0,0,-.199),(0,0,-.142),.003,.016)
    ell('ffdf8b',(0,0,.086),(.021,.021,.016))
    tube(gold,(.021,0,.065),(.021,0,.019),.004)
    set_part('slip')
    box('986340',(0,0,0),(.025,.178,.222),.01)
    box(light,(-.015,0,0),(.009,.159,.201),.004)
    for i in range(4):box('967c60',(-.021,0,.052-i*.034),(.004,.11-.01*(i%2),.007),0)
    set_part('pen')
    tube('7c513a',(0,0,0),(0,.022,.147),.011)
    tube(gold,(0,0,-.033),(0,0,0),.002,.011)
    set_part('cup')
    disc('afcdd2',0,0,0,.064,.183,.084)
    disc('d7ecea',0,0,.18,.085,.011)
    disc('90b8c0',0,0,.191,.075,.003)
    ell('ebf6eb',(.02,.065,.126),(.009,.007,.04))
    set_part('recall')
    disc('ffdc87',0,0,-.106,.099,.211,.106)
    ell(light,(0,0,0),(.111,.111,.127))
    for i in range(48):
        t=i*pi/12
        def at(t):return (.124*cos(t),.124*sin(t),.016*t-.102)
        tube('ffefae',at(t),at(t+pi/12),.009,n=8)
    for k in range(2):
        set_part('ink'+str(k))
        # Eight pen strokes, following the two rows on the ledger.
        for i,h in enumerate((.072,.04,.062,.046,.073,.053,.066,.036)):
            y=(i-3.5)*.033
            tube('ad712c',(0,y,0),(0,y+.018,h),.006,n=8)
            tube('f8d67f',(0,y+.018,h),(0,y+.03,.012),.005,n=8)
        tube(gold,(0,-.12,-.012),(0,.125,-.012),.004,n=8)
    for k in range(8):
        set_part('glint'+str(k))
        for sign in (-1,1):
            for axis in range(3):
                d=[0,0,0];d[axis]=sign*(.049 if axis==2 else .029)
                tube('ffe594' if axis!=2 else 'fff3bf',(0,0,0),d,.011,.0006,8)
    for k in range(7):
        set_part('vapor'+str(k))
        # A continuous surface avoids internal caps building up extra opacity.
        wisp=ell('fff8e3',(0,0,0),(1,1,1),n=24)
        for v in wisp.data.vertices:
            x,y,z=v.co
            u=(z+1)*.5
            r=.046*(1-.31*z)
            v.co=(x*r+.091*u+.032*sin(u*6+k*.35),
                  y*r*.91+.037*sin(u*5+k), .35*u)
    set_part('stream')
    tube('a5dbe1',(0,0,0),(0,0,-.2),.013,.018)
    tube('e9fbfa',(.012,0,0),(.015,0,-.199),.004)
    set_part('sponge')
    box('e5c36f',(0,0,0),(.128,.09,.045),.021)
    box('8eaf89',(0,0,-.022),(.124,.09,.012),.005)
    for k in range(5):
        set_part('foam'+str(k))
        for x,y,z,r in [(0,0,0,.044),(.041,.018,-.009,.031),(-.032,.026,-.008,.025)]:
            ell('ddf2ed',(x,y,z),(r,r,r),n=12)
            ell('ffffff',(x+.42*r,y-.44*r,z+.72*r),(r*.24,r*.24,r*.24),n=8)
    set_part('crumbs')
    for x,y,r in [(.012,.032,.048),(-.092,.046,.022),(.086,-.026,.016),(-.021,-.06,.018)]:
        ell('b7a77f',(x,y,.045),(r,r*.79,.004))
    set_part('meal')
    # Starter plate from illustrated_cafe, projected back to the tabletop.
    def garnish(tint,u,v,z,w,d,h,angle=0):
        ob=ell(tint,((-u+2*v)/78,(u+2*v)/78,z),(w/55.154,d/55.154,h))
        ob.rotation_euler.z=3*pi/4+angle
    garnish('fff5da',-4,-1.6,.05,5.3,5.5,.036)
    garnish('aa7548',3,-1.35,.053,5.5,5.5,.03)
    garnish('d5a362',3,-1.5,.068,5.4,5.36,.029)
    for off in (-2.3,0,2.3):
        garnish('ac7546',3+off,-1.5,.096-.003*abs(off),.45,3.64,.003,.52)
    for u,v in [(-2,-4),(0,-4.6),(-.6,-3.6)]:
        garnish('88a068',u,v,.094,1.85,1.86,.027)
    for u,v in [(4,1.7),(6.5,1.25)]:
        garnish('d28d47',u,v,.059,1.65,1.68,.011)
        garnish('efac61',u,v,.07,1.04,1.04,.003)
    set_part('kitchen')
    # Sink mixer knobs.
    for dx in (-.092,.092):
        disc('84a69a',10.5+dx,1.09,.724,.039,.044)
        disc('cfddce',10.5+dx,1.09,.767,.029,.054)
    # Rounded spout made as one mesh rather than overlapping pipe ends.
    import bpy
    path=bpy.data.curves.new('Mixer','CURVE')
    path.dimensions='3D';path.bevel_depth=.029;path.bevel_resolution=3;path.use_fill_caps=True
    spline=path.splines.new('BEZIER')
    points=[(1.102,.753),(1.102,1.101),(1.162,1.192),(1.48,1.192),(1.548,1.155),(1.548,1.12)]
    spline.bezier_points.add(len(points)-1)
    for t,(y,z) in zip(spline.bezier_points,points):
        t.co=(10.5,y,z);t.handle_left_type=t.handle_right_type='AUTO'
    ob=bpy.data.objects.new('Faucet',path)
    bpy.context.scene.collection.objects.link(ob)
    bpy.context.view_layer.objects.active=ob
    bpy.ops.object.select_all(action='DESELECT');ob.select_set(True)
    bpy.ops.object.convert(target='MESH')
    ob['part']='kitchen'
    mat=bpy.data.materials.get('89a99e') or bpy.data.materials.new('89a99e')
    ob.data.materials.append(mat)

"""Survey-specific interior faces and transverse bamboo vaults."""
import math
import numpy as np
import shapely as sh


def cut(polys,ax,sign,limit):
    # Clip a convex part and keep the fragments outside this plane.
    p=polys[-1]
    out,inside=[],[]
    for q in polys:
        a=(p[ax]-limit)*sign
        b=(q[ax]-limit)*sign
        if (a>0)!=(b>0):
            r=tuple(v+a/(a-b)*(w-v) for v,w in zip(p,q))
            out.append(r)
            inside.append(r)
        (out if b>0 else inside).append(q)
        p=q
    return out,inside


def subtract(model,x0,y0,z0,x1,y1,z1):
    for k,faces in model.items():
        new=[]
        for p in faces:
            if any(max(axis)<=lo or min(axis)>=hi for axis,lo,hi in zip(zip(*p),(x0,y0,z0),(x1,y1,z1))):
                new.append(p)
                continue
            for i,lo,hi in ((2,z0,z1),(1,y0,y1),(0,x0,x1)):
                if len(p)<3:break
                out,p=cut(p,i,-1,lo)
                if len(out)>=3:new.append(out)
                if len(p)<3:break
                out,p=cut(p,i,1,hi)
                if len(out)>=3:new.append(out)
        model[k]=new


def vault(model,f,portal):
    # Floor to crown clear height 2.35 m. A bamboo rib each side and
    # split channels running transversely between the two peaked roofs.
    u,v=portal['中'],portal['在']
    along=portal['向']=='u'
    reach=1.14
    w=.8
    if along:
        subtract(model,u-w,-v-reach,.008,u+w,-v+reach,2.375)
        f=f.sub(u,-v)
    else:
        subtract(model,v-reach,-u-w,.008,v+reach,-u+w,2.375)
        f=f.sub(v,-u,0,-math.pi/2)
    a=np.linspace(-math.pi/2,math.pi/2,15)
    points=[(.877*math.sin(t),2.055+.381*math.cos(t)) for t in a]
    for i,(x,z) in enumerate(points):
        f.rod((x,-reach,z+.056),(x,reach,z+.056),.072,'bfad6b' if i%3 else 'cdb873',n=7)
        if not i:continue
        l,h=points[i-1]
        f.q((l,-reach,h),(x,-reach,z),(x,reach,z),(l,reach,h),'b59356')
        for side in (-1,1):
            y=(reach-.08)*side
            f.rod((l,y,h),(x,y,z),.078,'846637',n=8)
    for x in (-.877,.877):
        f.b(x,0,1.087,.138,2*reach,2.022,'d6bf87')
        for y in (-reach+.08,reach-.08):
            f.rod((x,y,0),(x,y,2.09),.074,'92713c',n=8)


def face(q):
    t,p=q['中'],q['墙在']
    side=q['面']
    if side=='S':return t,-p,0.
    if side=='N':return t,-p,math.pi
    if side=='E':return p,-t,-math.pi/2
    if side=='W':return p,-t,math.pi/2
    a,b=q['朝向']
    return t,-p,math.atan2(-a,-b)


def panel(f,q,door=False,extra=False):
    x,y,a=face(q)
    w,h=q['宽'],q['高']
    # Place the inside reveal just within the 40 cm wall allowance.
    t=f.sub(x,y,q['底'],a)
    off=-.405 if not extra else .104
    frame='916443' if door else 'a07552'
    offset=-.019 if not extra else .019
    y=off+offset
    if door:
        t.b(0,off,h/2,w,.038,h,q['颜色'][1:])
        for z in (.14,h-.14):
            t.b(0,y,z,w-.089,.028,.08,frame)
        t.ball(w*.356,y+offset*2,.99,.046,'bb8c4e')
    else:
        t.sub(0,0,key='Windows').b(0,off,h/2,w,.028,h,'9cbcc5')
        if w>.66:t.b(0,y,h/2,.036,.031,h,'e4c795')
        if h>.72:t.b(0,y,h*.63,w,.041,.033,'e4c795')
        t.b(0,y,.014,w+.145,.17,.071,frame)
    t.b(0,y,h,w+.106,.078,.06,frame)
    for s in (-1,1):
        t.b(s*w*.5,y,h/2,.068,.089,h+.056,frame)

def shell(bounds,roofs):
    x,y,X,Y=bounds
    roof=roofs[0] if roofs else {}
    radius=roof.get('墙圆角')
    if radius:
        return sh.box(x+radius,y+radius,X-radius,Y-radius).buffer(radius,quad_segs=4)
    if '圆头深' in roof:
        sign=1 if roof['圆头在']=='右' else -1
        opposite=x if sign==1 else X
        end=(x if sign==-1 else X)-sign*roof['圆头深']
        points=[(end+sign*roof['圆头深']*math.cos(t),(Y+y+(Y-y)*math.sin(t))*.5)
                for t in np.linspace(-math.pi/2,math.pi/2,12)]
        return sh.Polygon([(opposite,y),*points,(opposite,Y)])
    return sh.box(*bounds)


def interior(model,f,row,plan,place):
    arches=0
    # The source copper bands wrap the full perimeter, even across a
    # threshold. Break them where the survey specifies doors and windows.
    if place=='杉下村' and 'cop' in model:
        hoop={'cop':model['cop']}
        for q in row['外观']['门']+row['外观']['窗']:
            x,y,a=face(q)
            x,y=x+.21*(-math.sin(a)),y+.21*math.cos(a)
            w,h=q['宽']*.5+.09,.385
            if q['面'] in ('E','W'):w,h=h,w
            if q['面']=='斜':w=h=.57
            subtract(hoop,x-w,y-h,q['底'],x+w,y+h,q['底']+q['高']+.09)
        model['cop']=hoop['cop']
    if place=='竹里村' and 'st0' in model:
        stone={'st0':model['st0']}
        for q in row['外观']['门']:
            x,y,a=face(q)
            w=q['宽']*.5+.075
            subtract(stone,x-w,y-.019,q['底']+.004,x+w,.16,q['底']+q['高']+.065)
            for side in (-1,1):
                f.b(x+side*w,-.176,q['底']+.53,.062,.519,1.072,'ac9f86')
        model['st0']=stone['st0']
    if not plan:return 0
    # Remove horizontal caps from the original stacked solid wall boxes:
    # e.g. the four exterior indigo courses are not mezzanine floors.
    roofs=row['外观']['屋顶']
    caps=[q['截面'][0][1] for q in roofs if q.get('截面') and len(q['截面'])==2 and q['截面'][0][1]==q['截面'][1][1]]
    domes=[q['从'] for q in roofs if q.get('形')=='圆顶']
    for mat,faces in model.items():
        if mat.startswith(('ro','rs','sof')):continue
        kept=[]
        for polygon in faces:
            x,y,z=zip(*polygon)
            if domes and mat.startswith('wa') and max(z)<domes[0]-.02 and min(max(x)-min(x),max(y)-min(y))>.0001:
                # The reference uses closed ellipsoids. Only their crowns
                # belong above the roof. Remove the buried hemispheres.
                continue
            if min(z)>.008 and max(z)-min(z)<.001 and min(max(x)-min(x),max(y)-min(y))>1.20:
                if not any(abs(z[0]-cap)<.005 for cap in caps+domes):
                    continue
            kept.append(polygon)
        model[mat]=kept
    for fitting in row['外观'].get('加的东西',[]):
        if fitting.get('名')=='门里台阶':
            q=row['外观']['门'][0]
            x=q['中']
            reach=.44+fitting['踏面']*fitting['级数']
            subtract(model,x-q['宽']/2,-reach,q['底']-.04,x+q['宽']/2,-.02,.06)
    if place=='竹里村':
        # The bamboo frames project 45 cm over the storey. Its inner wall
        # must still meet the furniture line at 40 cm from the eaves.
        for q in row['外观']['门']:
            if not row['外观']['加的东西'] or row['外观']['加的东西'][0].get('几拱',1)>1:continue
            x=q['中']
            for side in (-1,1):
                extent=row['宽']*.5-.24-(x*side+q['宽']/2+.065)
                if extent>.05:
                    u=x+side*(q['宽']*.5+.065+extent*.5)
                    f.b(u,-.347,1.656,extent,.096,1.142,'e7dcc1')
            f.b(x,-.347,2.19,q['宽']+.13,.096,.074,'e7dcc1')
    exterior=row['外观']
    parts=row['旁边的块']
    w,d=row['宽'],row['深']
    body=shell([-w/2,0,w/2,d],exterior['屋顶'])
    wings=[shell(q['范围'],q['屋顶']) for q in parts]
    # Main and secondary buildings in the survey were originally closed
    # solids. Remove transverse walls from the overlap of connected wings.
    outline=sh.union_all([body,*wings])
    if wings or place=='东角村':
        for cell in [body,*wings]:
            x,y,X,Y=cell.bounds
            if (X-x)>.82 and (Y-y)>.82:
                if place=='竹里村':continue
                if place=='杉下村':continue
                if place=='东角村' and not cell.equals(cell.envelope):
                    # The end cap is an ellipse. Remove only the internal chord.
                    for mat in list(model):
                        if not (mat.startswith('wa') or mat=='st0'):continue
                        model[mat]=[p for p in model[mat] if not (
                            abs(max(a[0] for a in p)-min(a[0] for a in p))<.001
                            and abs(max(a[1] for a in p)-min(a[1] for a in p))>Y-y-.01
                            and x+.2<p[0][0]<X-.2)]
                    continue
                subtract(model,x+.35,-Y+.35,.012,X-.35,-y-.35,2.24)
    if '楼梯' in plan:
        x,y,X,Y=plan['楼梯']['范围']
        subtract(model,x,-Y,.06,X,-y,plan['层'][-1]['地板高']+1.96)
    for floor,level in zip(plan['里面'],plan['层']):
        stage=level['地板高']
        color=floor['墙色'].lstrip('#')
        contour=(outline if not stage else body).buffer(-.394,join_style='mitre')
        # Rounded bays already have lantern windows dividing the curved part.
        # Do not close them, or the slopes of a low vault, with a flat liner.
        for piece in sh.get_parts(contour):
            pts=piece.exterior.coords
            for (x,y),(X,Y) in zip(pts,pts[1:]):
                if place=='东角村' and min(abs(x-X),abs(y-Y))>.001:continue
                lower=stage+.002
                H=stage+floor['净高']
                if place=='松林牧场':
                    # Low storage tail sits well below a conventional ceiling.
                    if max(y,Y)>d*.47:continue
                if place=='竹里村':
                    H=min(H,1.09 if row['层数']==1 else 2.67)
                if place=='极光湾' and stage>0:continue
                if place=='北角渔港':
                    H=min(H,exterior['层'][0]['高']-.04) if exterior['层'] else H
                if H<=lower:continue
                f.q((x,-y,lower),(X,-Y,lower),(X,-Y,H),(x,-y,H),color)
        for portal in floor.get('内门',[]):
            if portal.get('横拱'):
                vault(model,f,portal)
                arches+=1
    levels={n['层'] for n in plan['层']}
    for q in exterior['窗']:
        if q['层'] in levels:
            panel(f,q)
    for q in exterior['门']:
        if q['层'] in levels:panel(f,q,True)
    for q in plan.get('新加外门',[]):
        panel(f,q,True,True)
        panel(f,q,True)
    return arches

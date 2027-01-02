"""#740 abdefbde. Rebuild only the two streetcar depots and the harbour yard.
Run with tools/{town,shell,country} on PYTHONPATH and #740 available in Git.
"""
import json
import math
from pathlib import Path
import subprocess

import numpy as np

import cherry22
from cherry24 import triangles
from entry_finish import encode
import facades5
import interior_bake
import large_plan
import mesh


ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / 'game/terrain/places/tramhalls'
REV = 'abdefbde'


def source(name):
    return json.loads(subprocess.check_output(['git','-c','gc.auto=0','show',
        REV+':docs/design/world/codex/'+name],cwd=ROOT))


def building(h,region,doors):
    mesh.groups.clear()
    x,z=h['位置']['门面正中']
    c,s=h['位置']['往右']
    height=h['位置']['一楼地板海拔']
    plan=h['里面'][0]
    block,=h['体量']
    x0,_,r,d=block['范围']
    star=region=='star'
    top=block['顶']
    roof=block['屋顶']
    assert x0==-r and top==4.6
    f=facades5.Local(x,z,height,math.atan2(s,c),'Walls')
    base_index=len(doors)
    colors=h['颜色']
    paint=colors['大门']
    sill=colors['石线和框']
    brick='b47763' if star else 'bc7260'
    iron=colors['窗框']
    for face in 'SNEW':
        wall,lo,hi,sgn=facades5.face(f,-r,r,0,d,face)
        holes=[]
        for item in plan['门']+plan['窗']:
            if item.get('面')!=face:
                continue
            a,w,l,b=sgn*item['中'],item['宽'],item['高'],item.get('底',0)
            holes.append((a-w/2,a+w/2,b,b+l))
            t=wall.sub(a,0,b)
            if item.get('大门'):
                roller=w>3
                i=len(doors)
                doors.append([str(h['编号']),x+c*a,height,z+s*a,c,s,w,l,2 if roller else 0])
                leaf=t.sub(key=str(i))
                for k in (-1,1):
                    t.b(k*(w/2+.064),-.03,l*.5,.124,.17,l,sill)
                    t.b(k*(w/2+.025),.122,l*.5,.045,.15,l,iron)
                t.b(0,-.03,l+.074,w+.25,.18,.145,sill)
                if roller:
                    assert l==4.
                    t.b(0,-.014,l+.252,w+.29,.29,.207,iron)
                    leaf.b(0,.084,l/2,w-.026,.064,l-.024,paint)
                    for j in range(1,22):
                        leaf.b(0,.05,j*l/22,w-.035,.015,.017,mesh.shade(paint,.71))
                    leaf.b(0,.08,.04,w-.021,.076,.064,iron)
                else:
                    leaf.b(0,.09,l*.5,w-.024,.062,l-.024,paint)
                    for k in (-1,1):
                        leaf.b(0,.09+k*.035,.68,w-.17,.016,1.06,mesh.shade(paint,.78))
                        leaf.b(0,.09+k*.037,1.72,w-.17,.018,.73,'b7d0d2')
                        leaf.b(0,.09+k*.048,1.72,.037,.017,.75,paint)
                        leaf.b(0,.09+k*.05,1.78,w-.13,.017,.033,paint)
                        leaf.b(w*.35,.09+k*.075,1.03,.06,.093,.129,'d4ae6e')
            else:
                glass=t.sub(key='Pane5' if star else 'Windows')
                glass.b(0,.123,l/2,w,.018,l,'acced6')
                t.b(0,-.024,-.045,w+.22,.28,.086,sill)
                for k in (-1,1):
                    t.b(k*(w/2+.034),.023,l/2,.076,.22,l+.015,sill)
                    t.b(k*(w/2-.029),.106,l/2,.055,.101,l,iron)
                t.b(0,.018,l+.047,w+.17,.2,.09,sill)
                for j in range(1,4 if star else 2):
                    t.b(w*(j/(4 if star else 2)-.5),.112,l*.5,.033,.083,l,iron)
                t.b(0,.112,l*.68,w,.085,.036,iron)
                if not star:
                    for j in range(9):
                        def arch(alpha):
                            return (.61*math.cos(alpha),-.049,l+.051+.177*math.sin(alpha))
                        t.rod(arch(j*math.pi/9),arch((j+1)*math.pi/9),.052,sill,n=6)
        facades5.wall(wall,lo,hi,0,top,.013,brick,holes)
        prev=lo
        for start,end in sorted((a,b) for a,b,k,_ in holes if k==0)+[(hi,hi)]:
            wall.b((start+prev)*.5,-.013,block['石脚']*.5-.37,start-prev,.079,block['石脚']+.74,'877b70')
            prev=end
        wall.b((hi+lo)/2,-.023,4.43,hi-lo,.102,.11,sill)
        if face in 'SN':
            wall.tri((-r,0,top),(r,0,top),(0,0,top+roof['升高']),brick)
            wall.tri((r,.092,top),(-r,.092,top),(0,.092,top+roof['升高']),'cfb09a')
            wall.b(0,-.05,top+.175,2*r,.14,.35,sill)
    if star:
        # Large dial on the eastern gable, centred on the building.
        clock=f.sub(0,-.071,7.6)
        clock.rod((0,0,0),(0,-.114,0),1.1,'574934',n=32)
        clock.sub(key='PorchLight').rod((0,-.114,0),(0,-.124,0),.99,'f7e8c3',n=32)
        for j in range(12):
            sn,cs=math.sin(j*math.pi/6),math.cos(j*math.pi/6)
            clock.rod((.8*sn,-.14,.8*cs),(.92*sn,-.14,.92*cs),.021,iron)
        clock.rod((0,-.15,0),(-.43,-.15,.34),.046,iron)
        clock.rod((0,-.16,0),(.7,-.16,.29),.038,iron)
    slope=roof['升高']/r
    e=roof['出檐']
    peak=top+roof['升高']
    tin=f.sub(key='Roofs')
    for sign in (-1,1):
        edge=(r+e)*sign
        a,b=(edge,0.) if sign<0 else (0.,edge)
        def p(u,v,dz=0):
            return (u,v,peak-abs(u)*slope+dz)
        tin.q(p(a,-e),p(b,-e),p(b,d+e),p(a,d+e),roof['料'].split('#')[1])
        tin.q(p(a,d+e,-.096),p(b,d+e,-.096),p(b,-e,-.096),p(a,-e,-.096),'9e7452')
        for v in (-e,d+e):
            tin.q(p(a,v),p(a,v,-.096),p(b,v,-.096),p(b,v),'57493f')
        tin.b(edge,d/2,top-e*slope-.05,.082,d+2*e,.16,'534d48')
        for v in np.linspace(.19,d-.19,8):
            timber='74523f' if star else '49464b'
            tin.rod(p(0,v,-.155),p(sign*(r-.15),v,-.155),.084,timber)
            tin.rod((0,v,4.72),(sign*(r-.13),v,4.72),.073,timber)
            tin.rod((0,v,4.72),p(sign*r*.5,v,-.15),.046,timber)
            tin.rod((sign*r*.5,v,4.72),p(sign*r*.5,v,-.15),.046,timber)
    tin.rod((0,-e,peak),(0,d+e,peak),.079,'57493f',n=10)
    # Surveyed forecourt. No rails here or in the room: there is one global
    # track, not the conflicting local 1.1 m / 1.44 m decorative gauges.
    width=30 if star else 26
    f.b(0,-4.5,-.103,width,9.,.2,'c7bca5' if star else 'c5b7a4')
    assert len(doors)==base_index+4
    pieces=[(-1,triangles("Walls"))]+[(k,triangles(str(k))) for k in range(base_index,len(doors))]
    # Distant hulls use the same origin, eaves and pitch. Keep the apron
    # separate from the convex hull so it cannot lean on the gable.
    far=f.sub(key='Far')
    far.b(0,d/2,(top-.75)/2,2*r,d,top+.75,brick)
    for offset in (0,d):
        far.tri((-r,offset,top),(r,offset,top),(0,offset,peak),brick)
    for a,b in [(-r-e,0.),(0.,r+e)]:
        far.q(p(a,-e),p(b,-e),p(b,d+e),p(a,d+e),roof['料'].split('#')[1])
    far.q((-width/2,-9,-.003),(width/2,-9,-.003),(width/2,0,-.003),(-width/2,0,-.003),'c7bca5')
    return pieces

def gardens(patches):
    design=source('灯河港/地图/线状物.geojson')
    rows=[x['geometry']['coordinates'] for x in design['features']]
    assert [[24421.,13411.2],[24421.,13434.8]] in rows
    assert any([24435.1,13396.2] in row for row in rows)
    for mat,owner,addr,tri in cherry22.parts('fogport','yards'):
        if addr[1]==7726540:
            assert mat=='Timber' and len(tri)==24156
            # Keep the existing side and rear fence. Shorten the front
            # returns to clear the tram and extend the west fence to its post.
            p=tri[16632:16884]
            p[:,:,2]=13399.5+(p[:,:,2]-13399.5)*(8.7/11.7)
            p=tri[18384:18636]
            p[:,:,0]=24424.3+(p[:,:,0]-24424.3)*(9.68/12.7)
            mesh.groups.clear()
            b=mesh.Frame(24421.,13411.2,13.,key='Timber')
            for j in range(1,11):
                y=j*2.36
                h=.07-.17*j/10
                if j<10:b.b(0,y,h+.422,.094,.094,1.356,'927051')
                for level in (.32,.63,1.02):
                    b.b(0,y-1.18,h+level,.068,2.365,.108,'a2835a')
            patches[addr]=([16632,16884,18384,18636],
                           [(-1,tri[16632:16884]),(-1,tri[18384:18636]),(-1,triangles("Timber"))])
        if addr[1]==4029464:
            assert mat=='Stone' and len(tri)==1852
            # Preserve the original coping profiles and the joints at both ends.
            for block in (tri[1048:1058],tri[1172:1256]):
                pts=block[:,:,:3].reshape(-1,3)
                original=pts.copy()
                for j in range(7):
                    if j<2:
                        u,v=33.96667+2.56667*j,-3.63333-.38333*j
                        x,z=33.96667+.56667*j,-3.63333-.08333*j
                    else:
                        u,v=39.1-.875*(j-2),-4.4-2.*(j-2)
                        x,z=35.1+.125*(j-2),-3.8-2.15*(j-2)
                    mask=np.hypot(original[:,0]-24400-u,original[:,2]-13400-v)<.48
                    pts[mask,0]+=x-u
                    pts[mask,2]+=z-v
                block[:,:,:3]=pts.reshape(-1,3,3)
                a,b,c=block[:,:,:3].transpose(1,0,2)
                normal=np.cross(c-a,b-a)
                length=np.linalg.norm(normal,axis=1)
                valid=length>1e-6
                block[valid,:,3:6]=(normal[valid]/length[valid,None])[:,None]
            patches[addr]=([1048,1058,1172,1256],[(-1,tri[1048:1058]),(-1,tri[1172:1256])])


def build():
    OUT.mkdir(exist_ok=True)
    doors=[]
    patches={}
    for region,city,k in [('fogport','灯河港','17336'),('star','星川','17337')]:
        rows=source(city+'/房子设计/大房子/大房子.json')
        h,=[r for r in rows if str(r['编号'])==k]
        pieces=building(h,region,doors)
        # Verified ownership in atlas.bin: 22 old hull faces for the
        # harbour depot and 30 for Star (including the old apron).
        offset,cut = (6597069,[48,70]) if region=='fogport' else (15342968,[0,30])
        with (cherry22.GAME/'terrain/places/atlas.bin').open('rb') as atlas:
            atlas.seek(offset)
            old=cherry22.m.entry.places.read(atlas).reshape(-1,3,3)[slice(*cut)]
            assert len(old)==cut[1]-cut[0]
            assert np.linalg.norm(old.mean((0,1))-triangles('Far')[:,:,:3].mean((0,1)))<13.
        patches['tramhalls/atlas',offset]=(cut,[(-1,triangles('Far'))])
        for mat,_,addr,data in cherry22.parts(region,'houses',{k}):
            if mat==('Walls' if region=='star' else 'BeaconBrick'):
                batches=pieces
            else:
                batches=[(-1,triangles(mat))] if mesh.groups[mat] else []
            patches[addr]=([0,len(data)],batches)
        if region=='star':
            assert all(i['东西']=='杆' and i['半径']==.04 for i in h['里面的东西'])
            h['里面的东西']=[]
            plan=large_plan.normalize(h,region)
            payload,counts=interior_bake.Home(plan,region).export()
            assert counts==[1,6,10,0]
            (OUT/'star.bin').write_bytes(payload)
    gardens(patches)
    assert len(patches)==16 and len(doors)==8
    (OUT/'shell.bin').write_bytes(encode(doors,patches))
    print(doors)


if __name__=='__main__':
    build()

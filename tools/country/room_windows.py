"""Rebuild the #740 house plates from room-facing openings, leaving the
archive's atlas slots, exterior door pivots and public buildings intact.
Run once per village in a new Python process, like villages21.models().
"""
import zlib
from types import SimpleNamespace
from village_survey import *
import home_exteriors as exterior
from mesh import collision
import furnish


def plates(path,slug):
    ref = path.parent/'共用'/('十四个村的房子' if slug=='snowgate' else '二十一个村的房子')
    sys.path.insert(0,str(ref/'参考程序'))
    import 造型 as gen
    Z = gen.Z
    original = Z.win
    styles = []
    def capture(f,P,t,z,w,h,c,k='rect',fr='wh',mul=True,sill=None,sh=None,p=.7):
        # Use up the very same design choices, even where an opening has
        # gone. This keeps dormers, doors and extensions deterministic.
        if not Z.note(f,P,t,z,w,h,c,k,'窗',sh):return False
        c.lit(p)
        styles.append((fr,mul,sill,sh))
        return True
    Z.win = capture
    if slug=='snowgate':
        specs = unpack(ref,'造型输入/雪口驿.json')
        paint = unpack(ref,'材料.json')['雪口驿']
        houses = {r['编号']:r for r in unpack(path,'房子/雪口驿.json')}
        rooms = {r['编号']:r for r in unpack(path,'里面/雪口驿.json')}
        stream = ((k,houses[k],gen.wk.M,paint,rooms.get(k)) for k in gen.build(specs))
    else:
        import lao
        lao.win = capture
        stream = exterior.models(path)
    for key,h,model,materials,room in stream:
        frames = styles[:]
        styles.clear()
        if retained(slug,int(key)):continue
        if not room or h['种类'] not in ('house','cabin') or not frames:continue
        if h['用途']!='住家' and '人家' not in str(h['用途']):continue
        windows = h['外观']['窗']
        if model.get('gls0'):
            raise ValueError(('special frame',key,len(model['gls0'])))
        c = SimpleNamespace(ask=lambda *a:True,put=lambda *a:None,lit=lambda *a:False,NI=False,near=True,mid=True,ruin=False)
        fr,mul,sill,_ = max(frames,key=frames.count)
        for q in windows:
            x,y,angle = exterior.liner.face(q)
            frame = gen.wk.Fr(x,y,angle)
            kind = {'方':'rect','圆':'round','拱':'arch'}[q['形']]
            shade = q.get('窗板')
            if shade and shade.startswith('#'):materials[shade]={'颜色':shade}
            original(frame,Z.FC('f',0,0),0,q['底'],q['宽'],q['高'],c,kind,fr,mul,sill,q.get('窗板'))
            if q.get('并')==2:
                frame.box(fr,-.058,.085,q['底'],.058,.136,q['底']+q['高'])
        groups.clear()
        collision.clear()
        if slug=='snowgate':
            # Only the ground door has a separate hinged leaf in the entries
            # bank. Keep the original baked balcony doors in the shell.
            h['外观']['门']=[q for q in h['外观']['门'] if q['底']<1.9]
        exterior.house(path,(h,model,materials,room),[h['位置']['一楼地板海拔']],{},None)
        yield str(key),len(windows)


def new_drive(path,src,patches,write):
    import fences
    gate = next(r for r in unpack(path,'地图/小物件.geojson')['features']
                if r['properties']['kind']=='cgate_g2' and r['geometry']['coordinates']==[5794.65,8854.03])
    x,z = gate['geometry']['coordinates']
    def bed(a,b):return 91.74+.084*(b-z)
    groups.clear()
    f = Frame(x,z,bed(x,z),gate['properties']['angle'],'Fences')
    fences._gate(f,bed,1.75,'cgate_g2',sh.box(x+2,z-2,x+6,z+2))
    for k,off,v,c in packets(src,unpack(src,'village.json'),'village'):
        if k not in ('Shrubs','Kerb','Fences'):continue
        if k=='Shrubs':
            # Clip only the blocked opening, preserving the garden returns.
            patches['cut'+str(off)]=[x,z]
        elif k=='Kerb':
            points = v.copy()
            a = np.clip((2.24-abs(v[:,:,0]-x))/.7,0,1)*(abs(v[:,:,2]-z)<.66)
            points[:,:,1] += a*(np.minimum(v[:,:,1],91.602)-v[:,:,1])
            idx = np.flatnonzero(a.ravel()>0)
            patches['lower'+str(off)]=[len(v),idx.tolist(),points[:,:,1].ravel()[idx].tolist()]
        else:
            rows = np.array(groups['Fences'],'<f4')
            v = rows[:,:3,[0,2,1]]
            n = np.cross(v[:,2]-v[:,0],v[:,1]-v[:,0])
            l = np.linalg.norm(n,axis=1)
            good = l>1e-6
            rgba = np.column_stack([rows[good,3,:]/255.,np.ones(sum(good))])
            patches['gate'+str(off)] = [write(r.astype('<f4').tobytes()) for r in
               (v[good],np.repeat(n[good]/l[good,None],3,axis=0),np.repeat(rgba,3,axis=0))]


def wheat_plates(path,faces):
    from wheat_attics import HOMES, attic
    for key,h in faces.items():
        if 11091<=key<=11099:continue
        groups.clear()
        collision.clear()
        q=h['位置']
        level=q['一楼地板海拔']
        bed=level-q['门前台阶']*.17
        h['_survey']=(q['门前台阶'],)
        if key in (11059,11063):
            h['_indoor_flight']=True
            q['门前台阶']=0
            h['外观']['门'][0]['台阶']=0
        exterior.house(path,(h,None),[level],{},lambda x,z:bed)
        if key in HOMES:attic(h)
        f=exterior.owner(h)
        if key in (11042,11066,11082):
            # Local field gates. The hinge and braces go on the yard side.
            x,z,y,angle={11042:(7443.65,8555.46,70.55,2.706),
                         11066:(7478.15,8525.10,71.10,-1.52),
                         11082:(7278.43,8530.14,63.41,5.374)}[key]
            for sign in (-1,1):
                post=Frame(x,z,y,angle,'Stone').sub(1.925*sign,0)
                post.b(0,0,.36,.35,.35,1.52,'bda981')
                post.b(0,0,1.15,.39,.39,.08,'d2bd99')
                wing=post.sub(-sign*.17,.15,0,key='Timber')
                for i in range(5):
                    wing.b(0,.88,.18+i*.195,.052,1.70,.113,'8a6a48')
                for i in (.1,1.66):wing.b(.057*sign,i,.57,.058,.124,.95,'785736')
                wing.rod((sign*.047,.11,.15),(sign*.047,1.64,.96),.054,'886345',n=4)
                for i in (.2,.92):wing.rod((0,.022,i-.08),(0,.022,i+.08),.037,'393939',n=10)
        if key in (11059,11063):
            h['_jamb_start']=len(groups['Timber'])
            # Trim travels with the shop shell even when the room unloads.
            rise=level-bed
            u=h['外观']['门'][0]['中']
            paint=h['外观'].get('门颜色','#754c30')
            g=f.sub(u,0,-rise,key='Timber')
            for side in (-1,1):
                g.b(.541*side,-.18,1.08,.082,.47,2.16,paint)
            g.b(0,-.18,2.16,1.2,.48,.1,paint)
            g.b(0,-.19,2.21+rise/2,1.15,.4,rise+.02,'ede2cf')
        if key==11059:
            g=f.sub(0,0,0,key='Timber')
            g.rod((0,.012,4.915),(0,.092,4.915),.435,'497c67',n=40)
            g.sub(0,0,key='Windows').rod((0,.093,4.915),(0,.102,4.915),.37,'94c7ce',n=40)
            for i in range(23):
                a=i*math.tau/23
                dx,dz=math.cos(a),math.sin(a)
                end=(-1.68+.34*dx,.30+.16*dz,3.72+.06*dz)
                g.rod((-1.68+.07*dx,.2,4.78),end,.023,'eac473',.041,7)
                g.ball(*end,.042,'d39534',1,2.6,8)
            g.rod((-1.68,.22,4.43),(-1.68,.22,4.55),.205,'9b4931',.17,14)
        elif key==11063:
            g=f.sub(2.96,.08,1.15,key='Timber')
            g.rod((0,0,0),(0,.065,0),.29,'383231',.31,32)
            g.rod((0,.03,.23),(.14,.035,.82),.042,'4d3a34')
            g.ball(-.56,.02,.04,.135,'bf8851',.45,1.6,14)
            g.rod((-.56,.02,.18),(-.65,.02,.83),.037,'ac7147')
        yield str(key),len(h['外观']['窗'])


def bake(path,slug):
    src = ROOT/'wheat' if slug=='wheat' else ROOT/'wheat'/slug
    pages = {}
    duplicates = {}
    if slug=='snowgate':
        src = ROOT/'town/snowgate'
        with (src/'houses00.bin').open('rb') as stream:
            for mat,k in unpack(src,'houses.json')['streams'][0]:
                slot = (str(k),mat)
                if slot in pages:duplicates.setdefault(slot,[]).append(pages[slot])
                pages[slot] = stream.tell()
                for _ in range(4):chunk(stream)
    else:
        for name,off,v,cc in packets(src,unpack(src,'village.json'),'homes'):
            mat,_,owner=name.partition('#')
            pages[owner,mat]=off
    chunks = bytearray()
    def write(data):
        pos = len(chunks)
        chunks.extend(zlib.compress(data,7))
        return [pos,len(chunks)-pos,len(data)]
    patches={}
    total=0
    houses=[]
    if slug=='wheat':
        rooms = [h for f in ('麦丘','没有街名') for h in unpack(path,'房子设计/房子/'+f+'.json')]
        faces = {h['编号']:h for h in rooms}
        from dukou_halls import hall
        for id,n in [(11059,8),(11063,2)]:
            door = faces[id]['外观']['门'][0]
            (P/('mai_'+str(id)+'.bin')).write_bytes(hall(str(id),door['中'],n,slug))
        source = wheat_plates(path,faces)
    else:
        rooms = unpack(path,'里面/'+path.name+'.json')
        faces = {r['编号']:r for r in unpack(path,'房子/'+path.name+'.json')}
        source = plates(path,slug)
    for key,count in source:
        total+=count
        houses.append(key)
        mats = {name for owner,name in pages if owner==key} if slug=='wheat' else ('Timber','Joinery','Windows')
        if slug=='wheat':assert not [m for m in groups if groups[m] and m not in mats], (key,list(groups),mats)
        for mat in sorted(mats):
            if not groups[mat]:
                assert (key,mat) not in pages,(key,mat)
                continue
            rows = np.array(groups[mat],'<f4')
            v = rows[:,:3,[0,2,1]]
            n = np.cross(v[:,2]-v[:,0],v[:,1]-v[:,0])
            l = np.linalg.norm(n,axis=1)
            good = l>1e-6
            n = n[good]/l[good,None]
            rgba = np.column_stack([rows[good,3,:]/255.,np.ones(len(n))])
            arrays = (v[good],np.repeat(n,3,axis=0),np.repeat(rgba,3,axis=0))
            raw = [r.astype('<f4').tobytes() for r in arrays]
            if slug=='wheat' and key in ('11059','11063'):
                from dukou_halls import replacement
                h = faces[int(key)]
                end = int(good[:h['_jamb_start']].sum()) if mat=='Timber' else len(n)
                patch = replacement(v[good][:end],raw[2][:end*48],h['位置'],h['外观']['门'][0]['中'],1.36 if key=='11059' else .34,mat)
                if patch:raw=[part+block[end*stride:] for part,block,stride in zip(patch,raw,[36,36,48])]
            if slug=='dukou':
                # Pivots in the new floor survey already include the move.
                # Keep the lower sill cut when we re-emit the timber group.
                from dukou_halls import FLIGHTS, replacement
                if key in FLIGHTS:
                    h = faces[int(key)]
                    raw = replacement(v[good],raw[2],h['位置'],h['外观']['门'][0]['中'],FLIGHTS[key]*.17,mat) or raw
            for old in duplicates.get((key,mat),[]):patches[str(old)]=[]
            patches[str(pages[key,mat])]=[write(r) for r in raw]
    print(len(houses),'homes',total,'openings',len(patches),'panels',len(chunks))
    # Reposition hangings and their parent furniture together. Layouts
    # are immutable on disk and are copied only when an interior streams.
    catalog = unpack(ROOT/'town/furnish','catalog.json')
    layout = {}
    for room in rooms:
        k = room['编号']
        if str(k) not in houses:continue
        items = furnish.items({**faces[k],**room})
        if k in (12239,12287):
            for prop in items[0]:
                if k==12239 and prop[0].startswith('摇椅'):prop[1]=-3.34
                if k==12287 and prop[0].startswith('矮桌和坐垫'):prop[1]=1.57
        if k==11059:
            # Keep the sales table and its basket outside the return flight.
            for prop in items[0]:
                if prop[0].startswith('货桌') and prop[1]>0:prop[1],prop[3]=2.48,-3.31
                if prop[0].startswith('篮子') and prop[1]>0:prop[1],prop[3]=3.55,-3.31
        assert all(t[0] in catalog for t in items[0])
        # Wall-mounted kitchen shelves are part of the original stove mesh.
        # Only the stoves directly under a pane need the low variant.
        low = []
        for i,item in enumerate(items[0]):
            name,x,y,z,angle = item[:5]
            if not name.startswith('灶台和水槽_') or not name.endswith('@眠'):continue
            for win in faces[k]['外观']['窗']:
                X,Z,A = exterior.liner.face(win)
                if not y+1.18<win['底']+win['高'] or win['底']>=y+1.74:continue
                normal = -(x-X)*math.sin(A)+(z-Z)*math.cos(A)
                across = (x-X)*math.cos(A)+(z-Z)*math.sin(A)
                if -.91<normal<-.33 and abs(across)<.98+win['宽']/2 and math.cos(A-angle)<-.98:
                    low.append(i)
                    break
        layout[str(k)] = items+[low]
    (P/(slug+'_drapes.json')).write_bytes((json.dumps(layout,ensure_ascii=False,separators=(',',':'))+'\n').encode())
    if slug=="nanmai":new_drive(path,src,patches,write)
    header = json.dumps(patches,separators=(',',':')).encode()
    (P/(slug+'_windows.bin')).write_bytes(struct.pack('<I',len(header))+header+chunks)


if __name__=='__main__':
    bake(Path(sys.argv[1]),sys.argv[2])

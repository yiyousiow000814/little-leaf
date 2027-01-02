"""Prepare the four Dukou vestibules. Keep each world shell's triangle order
outside the entrance cut. Interior walk collision reuses its visible boxes.
"""
from village_survey import *
from villages14_inside import subtract
import zlib

FLIGHTS = {'11204':6,'11213':7,'11218':5,'11226':6}


def bank(path):
    data = path.read_bytes()
    n = struct.unpack_from('<I',data)[0]
    return json.loads(data[4:n+4]),data[4+n:]


def hall(k,u,steps,slug='dukou'):
    plans,body = bank(ROOT/'town/interior_data'/(slug+'.bin'))
    r = next(r for r in plans if r[0]==k)
    c = zlib.decompress(body[r[8]:r[8]+r[9]])
    patches,patch = bank(ROOT/'town/stair_fixes.bin')
    if slug+'/'+k in patches:
        p,n,*_ = patches[slug+'/'+k]
        c = zlib.decompress(patch[p:p+n])
    off = 4+struct.unpack_from('<I',c)[0]
    cfg = json.loads(c[4:off])
    box = np.frombuffer(c,'<f4',cfg[0][0]*20,off).reshape(-1,20).copy()
    tail = c[off+box.nbytes:]
    add = []
    def put(x,y,z,w,h,d,color,solid=True,src=None):
        if min(w,h,d)<.001:return
        item = (box[0] if src is None else src).copy()
        item[:12] = [w,0,0,x,0,h,0,y,0,0,d,z]
        if color:
            item[12:15] = np.array(list(bytes.fromhex(color)))/255
        if solid:cfg[1].append([0,len(box)+len(add)])
        add.append(item)

    radius = .57
    lo,hi = u-radius,u+radius
    rise = steps*.17
    end = .9+steps*.28
    if k=='11059':
        # Four treads, a full-depth landing and four treads to the right.
        end = 3.16
        hi += 1.12
    if k=='11063':end = .90
    for i,v in enumerate(box):
        # Split only ground-floor slabs and their finish. Keep all original
        # indices live, including the solids after a newly cut floor.
        x,y,z = v[[3,7,11]]
        w,h,d = v[[0,5,10]]
        if not (-.19<y<.01 and min(w,d)>.2 and h<.20):continue
        l,r,b,t = x-w/2,x+w/2,z-d/2,z+d/2
        if r<=lo or l>=hi or b>=.1 or t<=-end:continue
        orig = v.copy()
        solid = [0,i] in cfg[1]
        clips = [(l,r,b,-end),(l,lo,max(-end,b),t),(hi,r,max(-end,b),t)]
        first = True
        for x1,x2,z1,z2 in clips:
            if min(x2-x1,z2-z1)<.001:continue
            if first:
                v[[0,10,3,11]] = [x2-x1,z2-z1,(x1+x2)/2,(z1+z2)/2]
                first = False
            else:
                put((x1+x2)/2,y,(z1+z2)/2,x2-x1,h,z2-z1,None,solid,orig)
        assert not first
    if k=='11059':
        put(u,-rise-.087,-.377,1.14,.18,1.046,'967457')
        for i in range(4):
            put(u,(i-7)*.17-.091,-1.04-i*.28,1.14,.19,.28,'b28960')
            put(u+.71+i*.28,(i-3)*.17-.091,-2.59,.28,.19,1.14,'b28960')
        put(u,-.771,-2.59,1.14,.19,1.14,'967457')
        put(u+1.13,-.68,-1.20,1.12,1.36,1.64,'c4805a')
        for side in [-1,1]:
            stop=3.16 if side<0 else 2.02
            put(u+side*.6,-.68,-(stop+.38)/2,.06,1.36,stop-.38,'a7835f')
        put(u+.56,-.36,-3.185,2.26,.72,.05,'a7835f')
    elif k=='11063':
        put(u,-.43,-.096,1.14,.18,.712,'967457')
        for i in range(2):
            put(u,(i-1)*.17-.091,-.48-i*.28,1.14,.19,.28,'b28960')
    else:
        put(u,-rise-.087,-.377,1.14,.18,1.046,'967457')
        for i in range(steps):
            top = (i+1-steps)*.17
            put(u,top-.091,-1.04-i*.28,1.14,.19,.28,'b28960')
    for side in [-1,1]:
        if slug=='dukou':put(u+side*.6,-rise/2,-(end+.37)/2,.06,rise,end-.37,'a7835f')
        if slug=='wheat':continue
        put(u+side*.536,1.082-rise,-.183,.072,2.18,.482,'72472f',False)
    if slug=='dukou':put(u,2.182-rise,-.183,1.15,.172,.482,'72472f',False)
    if slug=='dukou':put(u,2.285-rise*.5,-.183,1.15,rise+.04,.397,'e4bf91',False)
    cfg[0][0]+=len(add)
    head = json.dumps(cfg,separators=(',',':')).encode()
    return struct.pack('<I',len(head))+head+box.tobytes()+np.array(add,dtype='<f4').tobytes()+tail


def replacement(v,raw,q,u,rise,name):
    o = np.array(q['门面正中'])
    rot = np.array([q['往右'],q['往屋里']])
    rot /= np.linalg.norm(rot,axis=1)[:,None]
    origin = np.array([o[0],q['一楼地板海拔'],o[1]])
    transform = np.array([[rot[0,0],0,rot[0,1]],[0,1,0],[rot[1,0],0,rot[1,1]]])
    verts = (v-origin)@transform.T
    cut = (verts[:,:,1].max(1)>-rise-.11)&(verts[:,:,1].min(1)<2.27)&(verts[:,:,2].min(1)<.54)&(verts[:,:,2].max(1)>-.15)&(verts[:,:,0].min(1)<u+.57)&(verts[:,:,0].max(1)>u-.57)
    # The deep masonry plinth under the wheat shops reaches the rear wall.
    # Leave room for the entire return flight, not just the reveal.
    grocery = rise==1.36 and name=='Stone'
    cafe = rise==.34 and name=='Stone'
    if grocery or cafe:
        cut |= (verts[:,:,1].min(1)<0)&(verts[:,:,2].min(1)<3.16)&(verts[:,:,2].max(1)>0)
    # Entire authored outside flight, including its buried side faces.
    retired = (verts[:,:,2].min(1)<-.18)&(verts[:,:,1].max(1)<.03) if name=='Panel_600_300_30_948e81' else np.zeros(len(v),bool)
    if not np.any(retired|cut):return
    color = np.frombuffer(raw,'<f4').reshape(-1,3,4)
    keep = ~(cut|retired)
    tri,paint = [v[keep]],[color[keep]]
    for i in np.flatnonzero(cut&~retired):
        t = {0:[verts[i]]}
        subtract(t,u-.57,-rise-.11,-.15,u+.57,2.27,.54)
        if grocery or cafe:
            subtract(t,u-.57,-rise-.12,.52,u+(.57 if cafe else 1.69),.04,.91 if cafe else 3.16)
        for poly in t[0]:
            points = np.asarray(poly)@transform+origin
            for j in range(1,len(points)-1):
                tri.append(points[[0,j,j+1]][None])
                paint.append(color[i:i+1])
    xyz = np.concatenate(tri)
    rgb = np.concatenate(paint)
    n = np.cross(xyz[:,2]-xyz[:,0],xyz[:,1]-xyz[:,0])
    w = np.linalg.norm(n,axis=1)
    ok = w>1.e-7
    return [np.asarray(a[ok],dtype='<f4').tobytes() for a in (xyz,np.repeat((n/np.maximum(w[:,None],1e-8))[:,None],3,1),rgb)]


def bake(s):
    entries = {str(r['编号']):r for r in unpack(s,'房子/渡口村.json')}
    data = bytearray()
    def write(blob):
        addr = len(data)
        data.extend(zlib.compress(blob,9))
        return [addr,len(data)-addr,len(blob)]
    info = {'cases':{},'shell':{},'move':[]}
    for k,count in FLIGHTS.items():
        u = entries[k]['外观']['门'][0]['中']
        info['cases'][k] = [round(count*.17,3),write(hall(k,u,count))]
    folder = ROOT/'wheat/dukou'
    for label,off,v,cc in packets(folder,unpack(folder,'village.json'),'homes'):
        name,_,k = label.partition('#')
        if k=='11202':info['move'].append(off)
        if k not in FLIGHTS:continue
        r = entries[k]
        fresh = replacement(v,cc,r['位置'],r['外观']['门'][0]['中'],FLIGHTS[k]*.17,name)
        if fresh:info['shell'][str(off)] = [write(a) for a in fresh]
    head = json.dumps(info,separators=(',',':')).encode()
    (P/'dukou_halls.bin').write_bytes(struct.pack('<I',len(head))+head+data)


if __name__=='__main__':
    bake(Path(sys.argv[1]))

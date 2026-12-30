"""Build Park Road and the twelve specified station homes from #740. Run with PYTHONPATH=tools/town;tools/wheat."""
from pathlib import Path
from collections import Counter
from copy import deepcopy
import json, struct, sys, zlib
import numpy as np
import interior_bake as ib

DEST = ib.OUT.parents[1]/'terrain/rooms/decor/park.bin'


class Library:
    def __init__(self, source):
        self.root = source/'共用/装修'
        self.path = self.root/'东西'
        self.data = bytearray()
        self.index = {'models':{}, 'walls':{}, 'plans':{}}
        self.info = {k:v for line in json.loads((self.path/'清单.json').read_bytes())
                     for k,v in line['文件'].items()}

    def store(self, data):
        offset = len(self.data)
        packet = zlib.compress(data,6)
        self.data.extend(packet)
        return [offset,len(packet),len(data)]

    def save(self):
        header = json.dumps(self.index,separators=(',',':'),ensure_ascii=False).encode()
        DEST.write_bytes(struct.pack('<I',len(header))+header+self.data)

    def model(self, key):
        if key in self.index['models']:
            return
        info = self.info[key]
        pieces = []
        self.index['models'][key] = pieces
        src = (self.path/(key+'.glb')).read_bytes()
        size = struct.unpack_from('<I',src,12)[0]
        doc = json.loads(src[20:20+size])
        assert all(set(n)<= {'children','name','mesh'} for n in doc['nodes'])

        def view(index):
            s = doc['bufferViews'][index]
            offset = size+28+s.get('byteOffset',0)
            return src[offset:offset+s['byteLength']]

        def data(index):
            acc = doc['accessors'][index]
            assert not acc.get('byteOffset')
            n = {'VEC3':12,'VEC2':8,'SCALAR':2}[acc['type']]
            assert doc['bufferViews'][acc['bufferView']].get('byteStride',n)==n
            return view(acc['bufferView'])[:n*acc['count']]

        triangles = 0
        for mesh in doc['meshes']:
            for prim in mesh['primitives']:
                attrs = prim['attributes']
                mat = doc['materials'][prim['material']]
                name = mat['name']
                pbr = mat['pbrMetallicRoughness']
                assert doc['accessors'][prim['indices']]['componentType']==5123
                indices = np.frombuffer(data(prim['indices']),'<u2').reshape((-1,3))
                triangles += len(indices)
                order = indices[:,::-1].astype('<i4').tobytes()
                vc = b''
                if 'COLOR_0' in attrs:
                    rgb = np.frombuffer(data(attrs['COLOR_0']),'<f4').reshape((-1,3))
                    vc = np.column_stack((rgb,np.ones(len(rgb),'<f4'))).tobytes()
                tex = []
                if 'baseColorTexture' in pbr:
                    i = doc['textures'][pbr['baseColorTexture']['index']]['source']
                    tex.append(self.store(view(doc['images'][i]['bufferView'])))
                if name.startswith('换图_'):
                    for suffix in ['底','权']:
                        tex.append(self.store((self.path/(key+'_'+name.split('_')[1]+'_'+suffix+'.png')).read_bytes()))
                pieces.append([name,pbr['roughnessFactor'],pbr['metallicFactor'],
                               pbr.get('baseColorFactor',[1]*4)[3],tex,
                               self.store(data(attrs['POSITION'])), self.store(data(attrs['NORMAL'])),
                               self.store(data(attrs['TEXCOORD_0'])),self.store(vc) if vc else [],self.store(order)])
        assert triangles==info['三角'],(key,triangles,info['三角'])


class Finish(ib.Home):
    """Re-emit the unmodified plan minus only the replaced finishes and lamps."""
    def __init__(self, h, rooms):
        super().__init__(deepcopy(h),'leaf')
        self.lit = []
        for r in rooms:
            i = r['层']-1
            zone, = [q for q in self.h['里面'][i]['房间']
                     if q['名']==r['名'] and q['范围']==r['范围']]
            zone.pop('画',None)
            zone.pop('护墙板',None)
            if r.get('地毯',{}).get('换掉原来的'):
                zone.pop('地毯')
            if any(a[0].startswith('灯_') for a in r['东西']):
                self.lit.append((self.h['外观']['层'][i]['底'],*r['范围']))

    def lamp(self,x,y,h,**kw):
        if not any(abs(z-self.z)<.01 and a<=x<=c and b<=y<=d for z,a,b,c,d in self.lit):
            super().lamp(x,y,h,**kw)


def panels(home, r, floor, z):
    # A stair landing and the next room often share open space. Only draw
    # on the actual partition segments, not every side of a room bounding box.
    a,b,c,d = r['范围']
    ht = floor['净高']
    for side,pos,lo,hi,sign in [('S',b,a,c,1),('N',d,a,c,-1),('W',a,b,d,1),('E',c,b,d,-1)]:
        along = side in 'SN'
        skin = {'S':.4,'N':home['深']-.4,'W':.4-home['宽']/2,'E':home['宽']/2-.4}[side]
        if abs(pos-skin)<.36:
            spans = [(lo,hi)]
            gaps = [e for group in ('门','窗') for e in home['外观'][group]
                    if e['面']==side and e['层']==r['层'] and not e.get('块')]
        else:
            spans = []
            for l,t,u,v in floor['隔墙']:
                if not along:
                    l,t,u,v=t,l,v,u
                if abs((v if sign>0 else t)-pos)<.001 and u>lo and l<hi:
                    spans.append((max(l,lo),min(u,hi)))
            gaps = [e for e in floor['内门'] if e['向']==('u' if along else 'v') and abs(e['在']-pos)<.08]
        holes = [(g['中']-g['宽']/2,g.get('底',0),g['中']+g['宽']/2,g.get('底',0)+g['高']) for g in gaps]
        for l,u in spans:
            for left,bottom,right,top in ib.cut((l,.002,u,ht),holes):
                wall = r['墙']
                key = wall['图案'] if wall['只画'] in ('四面',dict(S='前',N='后',W='左',E='右')[side]) else wall['其他墙']
                yield [key,side,pos+.004*sign,z,left,bottom,right,top]


def make(lib, h, row, source, *, district="leaf", finish_type=Finish, panel_fn=panels):
    rooms = row['房间']
    expect = ib.Home(deepcopy(h),district).export()[0]
    assert expect==source
    finish = finish_type(h,rooms)
    payload = finish.export()[0]
    assert finish.doors==ib_doors(source)
    plan = dict(bounds=[-h['宽']/2,h['宽'],h['深']],colors=row['色'],payload=lib.store(payload),panels=[],items=[],curtains=[],rugs=[],replace=[],lights=[])
    for r in rooms:
        i = r['层']-1
        z = h['外观']['层'][i]['底']
        assert r['墙']['只画'] in ('四面','前','后','左','右')
        for panel in panel_fn(h,r,h['里面'][i],z):
            key=panel[0]
            if key not in lib.index['walls']:
                lib.index['walls'][key] = lib.store((lib.root/'墙面'/(key+'.png')).read_bytes())
            plan['panels'].append(panel)
        if '窗帘' in r:
            plan['curtains'].append([*r['范围'],z,r['窗帘'][1]])
        if '地毯' in r:
            rug = r['地毯']
            plan['rugs'].append([*rug['范围'],z,rug['纹'],rug['色']])
        items = list(r['东西'])
        for q in r.get('换椅子',[]):
            a,b,c,d=q['范围']
            x,y=(a+c)/2,(b+d)/2
            plan['replace'].append([x,z,-y])
            items.append([q['换成'],x,y,0,{'前':180,'左':90,'后':0,'右':-90}[q['背靠']],q.get('色','')])
        for key,x,y,base,angle,code in items:
            lib.model(key)
            record = lib.info[key]
            solid = key.startswith(('椅_','地_','大_墙格'))
            plan['items'].append([key,x,z+base,-y,angle,code,record['盒'] if solid else []])
            if key.startswith('灯_'):
                u,v,w = record['灯位']
                assert not (u or v)
                plan['lights'].append([x,z+base+w,-y])
    lib.index['plans'][str(h['编号'])]=plan


def ib_doors(packet):
    return json.loads(packet[4:4+int.from_bytes(packet[:4],'little')])[3]


def build(root, decor):
    station={17655,17654,17653,17652,17651,17657,17656,17448,17449,17450,17451,17452}
    def read(street):
        return json.loads((decor/'小叶镇/装修'/(street+'.json')).read_bytes())
    records = {r['编号']:r for r in read('公园路')}
    records.update({r['编号']:r for street in ('站前街','没有街名') for r in read(street) if r['编号'] in station})
    assert station <= records.keys()
    lib = Library(decor)
    bank = (ib.OUT/'leaf.bin').read_bytes()
    start = 4+int.from_bytes(bank[:4],'little')
    plans = {int(p[0]):p for p in json.loads(bank[4:start]) if p[0].isdigit()}
    for h in ib.designs(root,'leaf'):
        if h['编号'] in records:
            p=plans[h['编号']]
            raw=zlib.decompress(bank[start+p[8]:start+p[8]+p[9]])
            make(lib,h,records[h['编号']],raw)
    assert len(lib.index['plans'])==len(records)==20
    lib.save()
    # Archive offsets are looked up by house id, never by map position.
    # Projecting upper floors need a shallower inner window reveal.
    facades = ib.OUT.parent/'leaf'
    ext = json.loads((facades/'houses.json').read_bytes())
    lookup = {}
    for i,stream in enumerate(ext['streams']):
        with (facades/('houses%02d.bin'%i)).open('rb') as fp:
            for kind,key in stream:
                offset = fp.tell()
                for _ in range(4):
                    raw,n = struct.unpack('<II',fp.read(8))
                    fp.seek(n,1)
                if kind not in ('Walls','Pane5') or int(key) not in records: continue
                record = records[int(key)]
                front = min(r['范围'][1] for r in record['房间'] if r['层']==2)
                if front>=.4: continue
                x,y,z,dx,dz=plans[int(key)][1:6]
                lookup.setdefault('town/leaf/houses%02d.bin'%i,{})[offset]=[int(key),x,y+3.2,z,dz,-dx,front/.4]
    assert sum(map(len,lookup.values()))==18
    DEST.with_name('linings.json').write_bytes((json.dumps(lookup,indent=1)+'\n').encode())
    totals=Counter()
    for p in lib.index['plans'].values():
        totals.update({k:len(p[k]) for k in ('panels','items','curtains','rugs','replace','lights')})
        totals['solid'] += sum(bool(item[-1]) for item in p['items'])
    print('Park Road and Station',len(records),len(lib.index['models']),totals)

if __name__=='__main__':
    build(Path(sys.argv[1]),Path(sys.argv[-1]))

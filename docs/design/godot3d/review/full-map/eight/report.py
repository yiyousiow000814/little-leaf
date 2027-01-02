from pathlib import Path
import gzip, json, struct, sys, zlib
import numpy as np

base = Path(__file__).parent
def packet(file, offset):
    with (Path('game') / file).open('rb') as f:
        f.seek(offset)
        n, k = struct.unpack('<II', f.read(8))
        data = zlib.decompress(f.read(k))
        assert len(data) == n
        return np.frombuffer(data, '<f4').reshape(-1,3,3)

def identify(lines):
    blocks = {name:packet(file, off) for name,file,off in [
        ('Junctions6514775','terrain/places/junctions.bin',6514775),
        ('Stone5577270','wheat/village.bin',5577270),
        ('Fences7228955','wheat/village.bin',7228955),
        ('Props21237359','wheat/village.bin',21237359)]}
    records = []
    for line in lines:
        if line.startswith('POINT '):
            gate, side, foot, pos = json.loads(line[6:])
        if not line.startswith('TRI '):
            continue
        ordinal, tri = json.loads(line[4:])
        target = np.array(tri, dtype='<f4')
        matches = []
        for name, a in blocks.items():
            idx, = np.where((a[:,0,0]==target[0,0]) & (a[:,0,2]==target[0,2]))
            for i in idx:
                diff = np.abs(a[i]-target)
                if diff[:,[0,2]].max()==0 and diff[:,1].max()<=.0001:
                    matches.append([name,int(i),float(diff[:,1].max())])
        records.append([gate, side, ordinal, matches])
    return records

def summarize(lines, rays):
    import collections
    walks = {}
    for line in lines:
        if line.startswith('WALK '):
            _, gate, side, steps = line.split()
            walks[int(gate), int(side)] = int(steps)
    assert len(walks)==16 and sum(l.startswith('GATE ') and l.endswith(' settled 18') for l in lines)==8
    contacts = identify(lines)
    counts = collections.Counter((i,side) for i,side,_,_ in contacts)
    for i in sorted({i for i,_ in walks}):
        print(i, [(walks[i,s],counts[i,s]) for s in [1,-1]])
    for offset in [-.3,0,.3]:
        missing = [k for u,k,x,z,hits in rays['59'] if abs(u-offset)<.01 and not any(
            ('/整平' in node or '/Pavement/' in node) and normal>0 for node,y,normal in hits)]
        print('59',offset,len(missing),missing)
    print('unique packet matches',sum(len(m)==1 for _,_,_,m in contacts),'of',len(contacts))
    return contacts

def sheets(folder):
    from PIL import Image, ImageDraw, ImageFont
    for group in [(5,10,42,53),(56,59,60,61)]:
        w,h=640,360
        canvas=Image.new('RGB',(3*w,4*(h+36)),'#f9f6ef')
        draw=ImageDraw.Draw(canvas)
        font=ImageFont.truetype('arial.ttf',21)
        for row,gate in enumerate(group):
            for col,(side,label) in enumerate(((1,'A'),(-1,'B'),(0,'Above'))):
                x,y=w*col,(h+36)*row
                with Image.open(folder/f'g{gate}_{side}.jpg') as im:
                    assert im.size==(1920,1080)
                    canvas.paste(im.resize((w,h),Image.Resampling.LANCZOS),(x,y+36))
                draw.text((x+10,y+5),f'{gate:02}   /   {label}',fill='#204942',font=font)
        canvas.save(base/f'gates-{group[0]}.jpg',quality=91,subsampling=0)

if __name__=='__main__':
    if len(sys.argv)==1:
        lines=(base/'walk.txt').read_text(encoding='utf8').splitlines()
        rays=json.loads(gzip.decompress((base/'rays.json.gz').read_bytes()))
        assert all(len(r)==264 for r in rays.values()) and len(rays)==8
        assert summarize(lines,rays)==json.loads((base/'matches.json').read_bytes())
    else:
        folder=Path(sys.argv[1])
        raw=(folder/'full.log').read_text(encoding='utf8').splitlines()
        assert not any('ERROR' in l for l in raw)
        lines=[l for l in raw if l.startswith(('Godot Engine','OpenGL','GATE ','POINT ','STOP ','BODY ','FACES ','TRI ','WALK ','WARNING:'))]
        rays={p.stem:list(map(json.loads,p.read_bytes().splitlines())) for p in folder.glob('*.jsonl') if p.stem.isdecimal()}
        contacts=summarize(lines,rays)
        sheets(folder)
        (base/'walk.txt').write_bytes(('\n'.join(l.rstrip() for l in lines)+'\n').encode())
        (base/'rays.json.gz').write_bytes(gzip.compress(json.dumps(rays,ensure_ascii=False).encode(),mtime=0))
        (base/'matches.json').write_bytes((json.dumps(contacts)+'\n').encode())

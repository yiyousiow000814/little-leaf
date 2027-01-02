from pathlib import Path
from math import floor
import sys,json,zlib,struct,hashlib,subprocess,concurrent.futures
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P/'modules'))
import interior_bake,large_plan,furnish
BASE='3329fe35cd690b3de160eb9009c7c2703b0e7a96'
def get(path,a,b):
    out=subprocess.check_output(['curl','-sSfL','--retry','2','-r',f'{a}-{b}',f'https://raw.githubusercontent.com/yiyousiow000814/little-leaf/{BASE}/{path}'])
    assert len(out)==b-a+1,(path,a,b,len(out));return out
def sha(b):return hashlib.sha256(b).hexdigest()
def check(r):
    h=json.loads((P/'source'/f'{r}.json').read_bytes())[0]
    source=large_plan.normalize(h,r); home=interior_bake.Home(source,r); data,counts=home.export()
    furn=furnish.items(source); payload=json.dumps(furn,ensure_ascii=False,separators=(',',':')).encode()
    sites=h.get('同样的还有',[dict(h['位置'],编号=h['编号'])])
    p=f'game/town/interior_data/{r}.bin';raw=get(p,0,262143);n,=struct.unpack_from('<I',raw);head=json.loads(raw[4:4+n]);ids={a[0]:a for a in head}
    index=json.loads(subprocess.check_output(['git','-C',str(P.parent/'repo'),'show',BASE+f':game/town/furnish/{r}.json']))
    current=[]; additions=[]
    for site in sites:
        i=str(site['编号']);x,z=site['门面正中'];y=site['一楼地板海拔'];a,b=site['往右']
        plan=[i,x,y,z,a,b,8.4,8.0,0,0,len(data),*counts,-4.,0.,4.,8.4]
        if i in ids:
            row=ids[i];a0=4+n+row[8];b0=a0+row[9]-1
            old=zlib.decompress(get(p,a0,b0));assert len(old)==int(row[10])
            f0,nc,rawc=index[i]; old_f=zlib.decompress(get(f'game/town/furnish/{r}.bin',f0,f0+nc-1))
            # Existing production home rows often predate extents suffix.
            assert row[:8]==plan[:8] and row[11:15]==counts
            current.append({'id':i,'interior_byte_equal':old==data,'furniture_exact_layout':json.loads(old_f)==furn,'old_room_sha':sha(old),'candidate_room_sha':sha(data),'old_furn_sha':sha(old_f)})
        else:
            assert i not in index; additions.append(plan)
    (P/'candidate'/f'{r}-room.raw').write_bytes(data)
    (P/'candidate'/f'{r}-furniture.json').write_bytes(payload)
    rs=dict(region=r,counts=counts,rooms=additions,existing=current,models=sorted(set(x[0] for x in furn[0])),room_sha256=sha(data),furniture_sha256=sha(payload),new_rows=len(additions),existing_rows=len(current),collider=len(home.collider),lights=len(home.lights),furniture=len(furn[0]),component_counts=[len(m)//80 for m in home.mesh])
    print(r,'new',len(additions),'existing',current,'room',counts,'furniture',len(furn[0]),flush=True)
    return rs
with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool: out=list(pool.map(check,['maple','fogport','cherry','crane']))
(P/'candidate'/'rooms-manifest.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n')

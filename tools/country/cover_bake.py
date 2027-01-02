"""Generate maps for the 768 metre streaming grid used in world.gd.
python tools/country/cover_bake.py PATH_TO_CODEX TEMPORARY_FOLDER [--reuse]
Use --reuse only to resume a job from identical inputs.
Requires numpy, scipy, Pillow, git and the specified #740 source revision.
"""
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
import subprocess as sp
import json, sys, os, time, struct, zlib
import numpy as np

SOURCE='732930c245ad1b22825e5b573528d2f5ba4a0cb5'
ROOT=Path(__file__).resolve().parents[2]
DEST=ROOT/'game/terrain/cover'
TILE=768

def worker(args):
    root,cache,name,rect=args
    sys.path.insert(0,str(cache))
    import cover
    outside=root/'城外'
    os.environ.pop('RAIL',None)
    os.environ['DEM']=str(cache/'dem.png')
    os.environ['COLOUR']=str(outside/'全图/地面颜色图.jpg')
    cover.S=1 if rect else 2
    out=cache/(name+'.npy')
    if '--reuse' in sys.argv and out.exists():
        return name,0
    t=time.monotonic()
    data=cover.build(str(outside/'格子'/name) if rect else str(root/name/'地图'),'城外' if rect else name,rect)
    rgba=data['out']
    assert not np.any(rgba[:,:,0][data['house']|data['road']|data['wall']|data['brook']])
    np.save(cache/(name+'.tmp.npy'),rgba)
    (cache/(name+'.tmp.npy')).replace(out)
    return name,round(time.monotonic()-t,2)

def page(task):
    tx,ty,patches,cache=task
    origin_x=tx*TILE+3
    origin_y=ty*TILE+3
    scale=max(p[0] for p in patches)
    plane=np.zeros((TILE*scale,TILE*scale,4),np.uint8)
    plane[:,:,3]=255
    town_mask=np.zeros(plane.shape[:2],bool)
    # Coarse rural masks first, then detailed plans. At overlapping town
    # boundaries a building or road exclusion on either plan wins.
    for density,name,(a,b,c,d) in sorted(patches):
        x,y=max(a,origin_x),max(b,origin_y)
        X,Y=min(c,origin_x+TILE),min(d,origin_y+TILE)
        src=np.load(cache/(name+'.npy'),mmap_mode='r')
        assert src.shape==(density*(d-b),density*(c-a),4),name
        data=src[(y-b)*density:(Y-b)*density,(x-a)*density:(X-a)*density]
        if density<scale:
            data=data.repeat(2,axis=0).repeat(2,axis=1)
        clip=np.s_[(y-origin_y)*scale:(Y-origin_y)*scale,(x-origin_x)*scale:(X-origin_x)*scale]
        if density==2:
            if town_mask[clip].any():
                overlap=town_mask[clip] & (plane[clip][:,:,0]==0)
                plane[clip]=data
                plane[clip][overlap]=(0,0,0,255)
            else:
                plane[clip]=data
            town_mask[clip]=True
        else:
            plane[clip]=data
    if not plane[:,:,0].any():
        return None
    key=f'{tx}_{ty}.bin'
    encoded=zlib.compress(plane,4)
    assert zlib.decompress(encoded)==plane.tobytes()
    (DEST/'pages'/key).write_bytes(struct.pack('<i',scale)+encoded)
    return key,scale,len(encoded)

def pack(cache,towns,grid):
    patches={}
    for density,entries in [(1,{k:v['范围'] for k,v in grid.items()}),(2,towns)]:
        for name,rect in entries.items():
            a,b,c,d=map(int,rect)
            for tx in range(max(0,(a-3)//TILE),(c-4)//TILE+1):
                for ty in range(max(0,(b-3)//TILE),(d-4)//TILE+1):
                    patches.setdefault((tx,ty),[]).append((density,name,(a,b,c,d)))
    (DEST/'pages').mkdir(exist_ok=True,parents=True)
    jobs=[(x,y,items,cache) for (x,y),items in sorted(patches.items(),key=lambda x:-max(k[0] for k in x[1]))]
    with ProcessPoolExecutor(4) as pool:
        pages=[p for p in pool.map(page,jobs) if p]
    index={k:s for k,s,b in pages}
    (DEST/'index.json').write_bytes((json.dumps(index,sort_keys=True,separators=(',',':'))+'\n').encode('ascii'))
    print('Pages',len(index),'compressed bytes',sum(b for _,_,b in pages))

def main(root,cache):
    cache.mkdir(exist_ok=True,parents=True)
    for name in ['cover.py','regions.py','地区范围.json','地区.json']:
        src=sp.check_output(['git','show',SOURCE+':docs/design/world/codex/共用/空地/程序/'+name],cwd=ROOT)
        (cache/name).write_bytes(src)
    # Use the same revision for slope exclusions as the cover generator.
    (cache/'dem.png').write_bytes(sp.check_output(
        ['git','show',SOURCE+':docs/design/world/codex/城外/全图/高度图_16位.png'],cwd=ROOT))
    towns=json.loads((cache/'地区范围.json').read_bytes())
    grid=json.loads((root/'城外/格子.json').read_bytes())['格子']
    todo=[(root,cache,k,None) for k in towns]+[(root,cache,k,v['范围']) for k,v in grid.items()]
    with ProcessPoolExecutor(4) as pool:
        jobs=[pool.submit(worker,t) for t in todo]
        for i,f in enumerate(jobs):
            try:print(i,*f.result(),flush=True)
            except Exception as e:print('Error',todo[i][2],repr(e),flush=True)
    for f in jobs:f.result()
    pack(cache,towns,grid)

if __name__=='__main__':
    os.environ['OPENBLAS_NUM_THREADS']='1'
    os.environ['PYTHONUTF8']='1'
    main(*map(lambda s:Path(s).resolve(),sys.argv[1:3]))

"""Re-test inserted platform triangles independently of legacy bundled geometry."""
import csv
import hashlib
import json
from pathlib import Path
import shutil
import struct
import subprocess
import sys
import zlib

import numpy as np

from rail36_archive import emit
from rail36_envelope import GAME, HOME


def block(data,pos):
    size,packed=struct.unpack_from("<II",data,pos)
    buf=zlib.decompress(data[pos+8:pos+8+packed])
    assert len(buf)==size
    return buf,pos+8+packed


def extract(data):
    start=4+struct.unpack_from("<I",data)[0]
    meta=json.loads(data[4:start])
    if isinstance(meta,dict):
        for key,(offset,surfaces,_) in meta.items():
            pos=start+offset
            for j,(_,n) in enumerate(surfaces):
                vertices,pos=block(data,pos)
                _,pos=block(data,pos)
                _,pos=block(data,pos)
                assert len(vertices)==n*36
                yield key+"/"+str(j),np.frombuffer(vertices,"<f4").reshape(-1,3)
        return
    for path,index in meta[1].items():
        for offset,at in zip(index[::2],index[1::2]):
            if at<0:continue
            packet,_=block(data,start+at)
            count=struct.unpack_from('<I',packet)[0]
            items=np.frombuffer(packet,'<i4',count,4).tolist()
            cursor=4+4*count
            for i in range(0,items.index(-2),2):
                n=items[i+1]
                if n:
                    yield f"{path}/{offset}/{i}",np.frombuffer(packet,'<f4',9*n,cursor).reshape(-1,3)
                cursor+=120*n
            assert cursor==len(packet)


def check(src,exe):
    folder=src/'platforms'
    folder.mkdir(exist_ok=True)
    shutil.copyfile(src/'poses.bin',folder/'poses.bin')
    records={}
    with (folder/'objects.bin').open('wb') as f:
        for path in ('places/platforms.bin','places/platforms_out.bin','outland/platforms.bin'):
            data=(GAME/path).read_bytes()
            records[path]=dict(sha256=hashlib.sha256(data).hexdigest(),triangles=0,items=0)
            for label,verts in extract(data):
                emit(f,path+':'+label,verts)
                records[path]['triangles']+=len(verts)//3
                records[path]['items']+=1
    subprocess.run([exe,folder],check=True)
    with (folder/'contacts.tsv').open(encoding='utf8') as f:
        report=dict(poses=(folder/'poses.bin').stat().st_size//120,
                    archives=records, contacts=list(csv.DictReader(f,delimiter='\t')))
    report['triangles']=sum(row['triangles'] for row in records.values())
    route=json.loads((src/'route.json').read_bytes())
    assert route['area']=='full' and report['poses']==route['poses']
    dest=HOME/'rail36/envelope/platforms.json'
    dest.write_text(json.dumps(report,indent=2,ensure_ascii=False)+'\n',encoding='utf-8',newline='\n')
    print(records,len(report['contacts']))


if __name__=='__main__':
    check(Path(sys.argv[1]),sys.argv[2])

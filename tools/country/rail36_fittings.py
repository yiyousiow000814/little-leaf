"""Match QA witnesses back to actual turnout, stop and catenary instances."""
from collections import defaultdict
import csv
import json
from pathlib import Path
import struct
import zlib
import numpy as np

from rail36_envelope import GAME


def fitting(rgb):
    # Use the source palette only within Chunk.instance from rails.py.
    for group, codes in [
        ("轨端车挡", "694738 704d36 c14639 f6eedc"),
        ("道岔设备", "7c7164 ab8334 d2b04a ebcb65 5a5556 989997 777374"),
        ("接触网支柱", "6f7d74 989888 bcb6a5 455853"),
        ("悬臂与斜撑", "708177 61716b d0bf95 cddbc9"),
        ("接触线", "59595b"),
    ]:
        if rgb in codes.split():
            return group
    return "其他轨旁实例"


def fittings(folder, dest):
    pages = json.loads((GAME/'rails/lines.json').read_bytes())
    wanted = defaultdict(list)
    rows = []
    with (folder/'contacts.tsv').open(encoding='utf8') as stream:
        for hit in csv.DictReader(stream, delimiter='\t'):
            if hit['mesh'].startswith('rails/') and hit['band']!='0' and int(hit['instance'])>=0:
                wanted[hit['mesh']].append(hit)
    # The scene only keeps instances close to the train. Match by transform,
    # not the index within that culled buffer.
    with (folder/'objects.bin').open('rb') as stream:
        while tag := stream.read(4):
            name = stream.read(struct.unpack('<I',tag)[0]).decode('utf-8')
            v,i,m = struct.unpack('<III',stream.read(12))
            stream.seek(48+v*12+i*4,1)
            if name not in wanted:
                stream.seek(48*m,1)
                continue
            instances = np.frombuffer(stream.read(48*m),'<f4').reshape(-1,12)
            page = int(name.split('/')[1])
            x,y,z,group,start,n,size = pages[page]
            with (GAME/f'rails/line_{group:02d}.bin').open('rb') as f:
                f.seek(start)
                data = zlib.decompress(f.read(n))
            assert size == len(data)
            sizes = struct.unpack_from('<6I',data)
            batch = {}
            for k in [4,5]:
                raw = np.frombuffer(data,'<f4',sizes[k]//4,24+sum(sizes[:k])).reshape(-1,16)
                for j,entry in enumerate(raw):
                    batch[entry[:12].tobytes()] = (k,j,entry)
            for h in wanted.pop(name):
                k,j,a = batch[instances[int(h['instance'])].tobytes()]
                q = a[12:15]
                rgb = ''.join('%02x'%v for v in np.rint(np.where(q<=.0031308,12.92*q,1.055*q**(1/2.4)-.055)*255).astype(int))
                centre = a[[3,7,11]]+[x,y,z]
                rows.append([int(h['route']),fitting(rgb),rgb,page,k,j,*centre[[0,2,1]].round(4),
                             *[round(float(h[key]),4) for key in ('start','end','x','z','y','high')]])
    assert not wanted
    with (dest/'fittings.csv').open('w',encoding='utf-8-sig',newline='') as stream:
        out = csv.writer(stream,lineterminator='\n')
        out.writerow(['轨道序号','见证点部件','归档色值','页','数组','原实例','中心X','中心Z','中心海拔',
                      '车中起米','车中止米','接触X','接触Z','接触海拔','区段最高米'])
        out.writerows(sorted(rows))

"""Verify PackedScene content without random node_ids.
Usage: python verify_b28_rebuild.py path/to/game/terrain/boats normalized_scene_manifest.json
Requires Python zstandard. Raw published SHA is still authoritative for copying
the exact already-built candidate; re-bakes must compare normalized SHA.
"""
from pathlib import Path
import argparse, hashlib, json, re, struct, zstandard
def decompress(path):
    buf=path.read_bytes()
    if buf[:4]!=b'RSCC' or buf[-4:]!=b'RSCC':
        raise ValueError(f'{path}: unexpected format')
    mode,bs,n=struct.unpack_from('<III',buf,4)
    if mode!=2:raise ValueError(f'{path}: expected zstd scene')
    blocks=n//bs+1
    sizes=struct.unpack_from('<'+'I'*blocks,buf,16)
    at=16+4*blocks
    out=[]
    d=zstandard.ZstdDecompressor()
    for size in sizes:
        out.append(d.decompress(buf[at:at+size],max_output_size=bs))
        at+=size
    raw=b''.join(out)
    if len(raw)!=n or at!=len(buf)-4:raise ValueError(f'{path}: malformed scene')
    return raw
PAT=struct.pack('<II',5,9)+b'node_ids\0'+struct.pack('<I',32)
def normalize(raw):
    matches=list(re.finditer(re.escape(PAT),raw))
    if len(matches)!=1:raise ValueError('Expected one explicit node_ids PackedInt32Array')
    count=struct.unpack_from('<I',raw,matches[0].end())[0]
    start=matches[0].end()+4
    end=start+count*4
    if not 1<=count<=1000 or end>=len(raw):raise ValueError('Invalid node_ids array')
    # Exclude only the random node-ID data; retain field name, type, length and
    # every other serialized byte (meshes, textures, transforms, materials).
    return raw[:start]+bytes(count*4)+raw[end:],start,end,count
def check(folder,manifest):
    rows=json.loads(manifest.read_text())
    fails=[]
    for row in rows:
        path=folder/row['scene']
        if not path.exists():
            fails.append(row['scene']+': missing');continue
        content,start,end,n=normalize(decompress(path))
        digest=hashlib.sha256(content).hexdigest()
        if digest!=row['canonical_sha256'] or n!=row['node_ids_count']:
            fails.append(row['scene']+': canonical content mismatch')
    print(f'{len(rows)-len(fails)}/{len(rows)} canonical PackedScene hashes match (excluding random node_ids only)')
    for error in fails:print(error)
    return not fails
if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('directory',type=Path);parser.add_argument('manifest',type=Path)
    a=parser.parse_args()
    raise SystemExit(0 if check(a.directory,a.manifest) else 1)

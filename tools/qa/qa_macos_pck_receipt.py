#!/usr/bin/env python3
"""Compare every packed resource. Only two proven non-semantic typed ID fields are masked."""
import ctypes as c
import ctypes.util
import hashlib
import json
import mmap
import struct
import sys
from pathlib import Path

SCENE_FIELDS = {
    ".godot/exported/133200997/export-3070c538c03ee49b7677ff960a3f5195-main.scn": 1,
    ".godot/imported/leaf_coin_3d.glb-6ef5379a5380142faea0d84ea03e3bc5.scn": 2,
}

def sha(b):
    return hashlib.sha256(b).hexdigest()

def ledger(rows):
    return sha(json.dumps(rows,separators=(",",":"),ensure_ascii=False).encode("utf-8"))

def zstd_applet():
    try:
        from compression import zstd
        return zstd
    except ImportError:
        pass
    if sys.platform == "darwin":
        opts = ["/opt/homebrew/lib/libzstd.1.dylib", "/opt/homebrew/opt/zstd/lib/libzstd.1.dylib", ctypes.util.find_library("zstd")]
    else:
        opts = ["libzstd.so.1", ctypes.util.find_library("zstd")]
    for name in opts:
        if not name: continue
        try: z = c.CDLL(name)
        except OSError: continue
        z.ZSTD_decompress.argtypes = (c.c_void_p,c.c_size_t,c.c_void_p,c.c_size_t)
        z.ZSTD_decompress.restype = c.c_size_t
        z.ZSTD_isError.argtypes = (c.c_size_t,)
        z.ZSTD_isError.restype = c.c_uint
        return z
    raise RuntimeError("Runner has no usable Zstandard decompressor; cannot qualify normalized PCK")

def zstd_one(data, cap, z):
    if hasattr(z,"ZstdDecompressor"):
        dec=z.ZstdDecompressor()
        plain=dec.decompress(data,max_length=cap+1)
        assert len(plain)<=cap and dec.eof and not dec.unused_data, "Invalid bounded Godot Zstd block"
        return plain
    dst = c.create_string_buffer(cap)
    src = c.create_string_buffer(data)
    result = z.ZSTD_decompress(dst,cap,src,len(data))
    assert not z.ZSTD_isError(result) and result <= cap, "Invalid Godot Zstd block"
    return dst.raw[:result]

def normalized_pack_entry(name,payload):
    if name not in SCENE_FIELDS:
        return (len(payload),sha(payload))
    data=bytes(payload)
    if data[:4]==b"RSCC":
        mode,block,size=struct.unpack_from("<III",data,4)
        assert mode==2 and block==4096 and 0<size<1000000
        parts=struct.unpack_from("<"+"I"*(size//block+1),data,16)
        cursor=16+4*len(parts)
        z=zstd_applet()
        decoded=bytearray()
        for length in parts:
            assert cursor+length<=len(data)-4
            decoded.extend(zstd_one(data[cursor:cursor+length],block,z))
            cursor+=length
        assert data[cursor:]==b"RSCC" and len(decoded)==size
        data=bytes(decoded)
    else:
        assert data[:4]==b"RSRC"
    needle=b"node_ids\0"+struct.pack("<I",32)
    assert data.count(needle)==1
    size_offset=data.index(needle)+len(needle)
    count,=struct.unpack_from("<I",data,size_offset)
    assert count==SCENE_FIELDS[name]
    start=size_offset+4
    end=start+4*count
    assert data[end:end+19]==struct.pack("<II",5,11)+b"conn_count\0"
    normalized=data[:start]+b"\0"*(end-start)+data[end:]
    return (len(normalized),sha(normalized))

def receipt(path):
    with path.open("rb") as f, mmap.mmap(f.fileno(),0,access=mmap.ACCESS_READ) as data:
        magic,fmt,maj,minor,patch,flags,base=struct.unpack_from("<4s5IQ",data)
        assert magic==b"GDPC" and fmt in (2,3) and (flags & ~2)==0
        directory=struct.unpack_from("<Q",data,32)[0] if fmt==3 else 96
        n,=struct.unpack_from("<I",data,directory)
        assert 0<n<100000
        cursor=directory+4
        known={}
        raw_textures={}
        for _ in range(n):
            width,=struct.unpack_from("<I",data,cursor)
            cursor+=4
            assert 0<width<=4096
            path=data[cursor:cursor+width].rstrip(b"\0").decode("utf-8").removeprefix("res://")
            cursor+=width
            off,size,old_md5,ef=struct.unpack_from("<QQ16sI",data,cursor)
            cursor+=36
            assert ef==0 and path not in known and "\\" not in path and "://" not in path
            assert not path.startswith("/") and ".." not in path.split("/")
            start=base+off
            assert 0<=start<=start+size<=len(data)
            payload=data[start:start+size]
            assert hashlib.md5(payload).digest()==old_md5
            known[path]=normalized_pack_entry(path,payload)
            if path.endswith((".ctex",".ctexarray",".ctex3d")):
                raw_textures[sha(path.encode("utf-8"))]=sha(payload)
        assert set(SCENE_FIELDS) <= set(known)
        assert raw_textures
        whole=sorted((k,*v) for k,v in known.items())
        return {"engine":[maj,minor,patch],"count":n,
                "paths_sha256":ledger([k for k,_,_ in whole]),
                "normalized_pck_sha256":ledger(whole),
                "compiled_texture_count":len(raw_textures),
                "raw_compiled_texture_sha256":ledger(sorted(raw_textures.items())),
                "compiled_texture_path_hashes":raw_textures}

if __name__=="__main__":
    print(json.dumps(receipt(Path(sys.argv[1])),sort_keys=True,ensure_ascii=True))

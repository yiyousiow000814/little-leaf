#!/usr/bin/env python3
"""Strict Mach-O package comparator: never drop a signature difference without code proof."""
import hashlib
import json
import struct
import sys
from pathlib import Path

FAT64 = 0xCAFEBABF
FAT = 0xCAFEBABE
MACH64 = 0xFEEDFACF
LC_CODE_SIGNATURE = 0x1D
CS_SUPERBLOB = 0xFADE0CC0
CS_DIRECTORY = 0xFADE0C02
ARCHS = {0x1000007:"x86_64",0x100000c:"arm64"}

def digest(data):
    return hashlib.sha256(data).hexdigest()

def exe_receipt(data, resource_seal=None, info_seal=None):
    magic,count = struct.unpack_from(">II",data)
    assert magic in (FAT,FAT64) and count==len(ARCHS)
    pos=8; out={}; ranges=[]
    for _ in range(count):
        if magic==FAT:
            cpu,sub,off,size,align=struct.unpack_from(">IIIII",data,pos)
            pos+=20
        else:
            cpu,sub,off,size,align,_=struct.unpack_from(">IIQQII",data,pos)
            pos+=32
        assert cpu in ARCHS and ARCHS[cpu] not in out
        assert 0<align<=20 and off%(1<<align)==0 and 0<off<=off+size<=len(data)
        ranges.append((off,off+size))
        view=memoryview(data)[off:off+size]
        sig_prefix,pcpu,psub,_,ncmd,command_size,_,_=struct.unpack_from("<IIIIIIII",view)
        assert sig_prefix==MACH64 and pcpu==cpu and psub==sub and ncmd<2000
        cursor=32; target=[]
        cmds=[]
        for i in range(ncmd):
            cmd,n=struct.unpack_from("<II",view,cursor)
            assert n>=8 and cursor+n<=32+command_size
            cmds.append([cmd,n,digest(view[cursor:cursor+n])])
            if cmd==LC_CODE_SIGNATURE:
                assert n==16
                _,_,sig_off,sig_size=struct.unpack_from("<IIII",view,cursor)
                target.append((sig_off,sig_size))
            cursor+=n
        assert cursor==32+command_size and len(target)==1
        sig_off,sig_size=target[0]
        assert cursor<sig_off and sig_off+sig_size==len(view)
        sig=view[sig_off:]
        sign_magic,blob_length,nslots=struct.unpack_from(">III",sig)
        assert sign_magic==CS_SUPERBLOB and 0<nslots<40 and 12+8*nslots<=blob_length<=len(sig)
        assert not any(sig[blob_length:]), "unexpected nonzero signature bytes outside SuperBlob"
        slots=[]; flags=[]
        for i in range(nslots):
            index,p=struct.unpack_from(">II",sig,12+i*8)
            assert 12+8*nslots<=p<=p+8<=blob_length
            typ,length=struct.unpack_from(">II",sig,p)
            assert 8<=length<=blob_length-p
            entry=sig[p:p+length]
            slots.append([index,typ,length,digest(entry)])
            if typ==CS_DIRECTORY:
                _,_,version,flag,hash_offset,_,special_count,code_count,limit=struct.unpack_from(">IIIIIIIII",entry)
                hsize,htype,_,page=struct.unpack_from(">BBBB",entry,36)
                assert flag&2 and limit==sig_off and 0<page<28 and code_count>0
                assert 0<=hash_offset-special_count*hsize<=hash_offset<=hash_offset+code_count*hsize<=len(entry)
                assert code_count==(limit+(1<<page)-1)//(1<<page)
                alg={1:"sha1",2:"sha256",3:"sha256",4:"sha384"}[htype]
                for idx in range(code_count):
                    check=hashlib.new(alg,view[idx*(1<<page):min((idx+1)*(1<<page),limit)]).digest()[:hsize]
                    assert check==entry[hash_offset+idx*hsize:hash_offset+(idx+1)*hsize],"signature page failed"
                val=dict(version=version,flags=flag,code_pages=code_count,hash_type=htype,code_page_array_sha256=digest(entry[hash_offset:hash_offset+code_count*hsize]))
                if resource_seal is not None:
                    assert info_seal is not None and special_count>=3
                    bounds = {slot:hash_offset - slot*hsize for slot in (1,3)}
                    for slot,raw in ((1,info_seal),(3,resource_seal)):
                        at=bounds[slot]
                        assert entry[at:at+hsize]==hashlib.new(alg,raw).digest()[:hsize], f"signature special slot {slot} failed"
                    at=bounds[3]
                    # Actual hash of already-validated CodeResources, nothing else.
                    val["code_directory_only_resource_slot_masked"] = digest(bytes(entry[:at])+bytes(hsize)+bytes(entry[at+hsize:]))
                flags.append(val)
        assert flags, "Missing validated adhoc CodeDirectory"
        out[ARCHS[cpu]]=dict(subtype=sub,file_off=off,slice_length=size,align_log2=align,code_length=sig_off,code_before_signature_sha256=digest(view[:sig_off]),signature_length=sig_size,signature_sha256=digest(sig),commands=cmds,slots=slots,validated_code_directories=flags)
    p=pos
    for start,end in sorted(ranges):
        assert p<=start and not any(data[p:start]),"unexpected fat headers/gaps"
        p=end
    assert not any(data[p:]),"unexpected fat file trailing data"
    return out

if __name__=="__main__":
    p=Path(sys.argv[1])
    print(json.dumps(exe_receipt(p.read_bytes()),sort_keys=True))

#!/usr/bin/env python3
"""Optional #740 11051-only hold: derive the exterior window proxy without altering its material or any vertex attribute."""
import argparse,copy,hashlib,json,struct,subprocess
from pathlib import Path
REF={"windows":"d74c88ff3114c2f5803dcdfc721122606bc16bd1","51":"414dca911fada356d088054a2eb228f55b6137f5","84":"6855df5b0a184a1ea649438bae52ed06fe0778f0"}
def rec(data):
    assert data[:4]==b"glTF" and struct.unpack_from("<II",data,4)==(2,len(data))
    n,tag=struct.unpack_from("<I4s",data,12); assert tag==b"JSON"
    j=json.loads(data[20:20+n]);size,tag=struct.unpack_from("<I4s",data,20+n);assert tag==b"BIN\0" and size==len(data)-28-n
    return j,data[n+28:]
def blob(d):return hashlib.sha1(("blob %d\0"%len(d)).encode()+d).hexdigest()
def trip(j,b,i):
    a=j["accessors"][i];v=j["bufferViews"][a["bufferView"]];fmt={"VEC3":"<fff","SCALAR":"<I"}[a["type"]]
    assert (a["type"],a["componentType"]) in [("VEC3",5126),("SCALAR",5125)]
    assert v.get("buffer",0)==0 and "sparse" not in a
    step=v.get("byteStride",struct.calcsize(fmt));o=v.get("byteOffset",0)+a.get("byteOffset",0)
    return [struct.unpack_from(fmt,b,o+k*step) for k in range(a["count"])]
def derive(objs):
    for k,v in objs.items():assert blob(v)==REF[k]
    by={k:rec(v) for k,v in objs.items()}
    def xbox(id):
        j,_=by[id];assert len(j["nodes"])==1 and j["nodes"][0]=={"name":"house_"+id,"mesh":0}
        v=[j["accessors"][p["attributes"]["POSITION"]] for p in j["meshes"][0]["primitives"]]
        return min(a["min"][0] for a in v),max(a["max"][0] for a in v)
    boxes={k:xbox(k) for k in ("51","84")}
    j,bin0=by["windows"];js=copy.deepcopy(j);nb=bytearray(bin0);stats=[]
    assert j["nodes"]==[{"mesh":0,"name":"window_rooms"}] and len(j["meshes"])==1
    for i,p in enumerate(j["meshes"][0]["primitives"]):
        assert p.get("mode",4)==4
        pos=trip(j,bin0,p["attributes"]["POSITION"]);idx=[r[0] for r in trip(j,bin0,p["indices"])]
        keep=[];other=[];hosts=[]
        for pt in pos:
            own=[h for h,(a,b) in boxes.items() if a<=pt[0]<=b]
            assert len(own)==1,("unresolved window vertex",pt,own);hosts.append(own[0])
        for o in range(0,len(idx),3):
            ids=idx[o:o+3]; assert len({hosts[v] for v in ids})==1,("triangle spans houses",ids)
            (keep if hosts[ids[0]]=="51" else other).extend(ids)
        assert keep and other and len(keep)+len(other)==len(idx)
        block=struct.pack("<%dI"%len(keep),*keep);nb.extend(b"\0"*(-len(nb)%4))
        new_view=len(js["bufferViews"]);js["bufferViews"].append({"buffer":0,"byteOffset":len(nb),"byteLength":len(block),"target":34963});nb+=block
        a={"bufferView":new_view,"componentType":5125,"count":len(keep),"type":"SCALAR","min":[min(keep)],"max":[max(keep)]}
        new_index=len(js["accessors"]);js["accessors"].append(a);js["meshes"][0]["primitives"][i]["indices"]=new_index
        stats.append([j["materials"][p["material"]]["name"],len(keep)//3,len(other)//3])
    nb.extend(b"\0"*(-len(nb)%4));js["buffers"][0]["byteLength"]=len(nb)
    s=json.dumps(js,ensure_ascii=False,separators=(",",":")).encode();s+=b" "*(-len(s)%4)
    out=struct.pack("<4sII",b"glTF",2,28+len(s)+len(nb))+struct.pack("<I4s",len(s),b"JSON")+s+struct.pack("<I4s",len(nb),b"BIN\0")+nb
    jj,bb=rec(out); assert bb[:len(bin0)]==bin0 and js["materials"]==j["materials"] and js.get("images")==j.get("images") and js["accessors"][:len(j["accessors"])]==j["accessors"]
    for i,p in enumerate(j["meshes"][0]["primitives"]):assert jj["meshes"][0]["primitives"][i]["attributes"]==p["attributes"]
    return out,stats,boxes
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("git_dir");p.add_argument("output",type=Path);args=p.parse_args()
    objs={k:subprocess.check_output(["git","--git-dir="+args.git_dir,"cat-file","blob",v]) for k,v in REF.items()}
    o,s,b=derive(objs)
    if args.output.exists() and args.output.read_bytes()!=o: raise SystemExit("Refuse changing existing output")
    args.output.write_bytes(o);print(json.dumps({"material_11051_triangles_11084_triangles":s,"shell_x_bounds":b,"git_blob":blob(o),"bytes":len(o)},indent=2))

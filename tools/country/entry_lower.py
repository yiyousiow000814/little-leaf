"""Recut existing below-floor door leaves from source rather than filling indoor stairs.
Usage: python tools/country/entry_lower.py MAP SOURCE_ENTRIES DEST CLIP_DLL IDS
IDS is a two-column CSV of district and selected house, without header.
"""
from pathlib import Path
from collections import defaultdict
import csv, ctypes, json, sys, tempfile
import entry
from entry_audit import decode
from entry_finish import encode

def offsets(root):
    result={}
    for p in root.glob("*/房子/*.json"):
        houses=json.loads(p.read_bytes())
        if not isinstance(houses,list):continue
        for h in houses:
            if not isinstance(h,dict):continue
            ext=h.get('外观',{})
            if not any(isinstance(v,dict) and v.get('名')=='门里台阶' for v in ext.get('加的东西',[])):continue
            q=ext['门'][0]
            assert q['底']<0 and q['面']=='S'
            result[str(h['编号'])]=q['底']
    return result

def build(root,src,dest,clip,ids):
    depth=offsets(root)
    todo=defaultdict(set)
    for slug,key in csv.reader(ids.read_text(encoding='utf-8-sig').splitlines()):
        todo[slug].add(key)
    lib=ctypes.CDLL(str(clip))
    ledger=json.loads((src/'ledger.json').read_bytes())
    with tempfile.TemporaryDirectory() as tmp:
        for record in ledger:
            slug=record[0]
            if slug not in todo:continue
            gates,packets=decode(src/(slug+'.bin'),True)
            anchors=entry.places.read_json(entry.base/slug/'houses.json')['anchors']
            plans=entry.interiors(slug)
            selected={}
            mapping={}
            for idx,row in enumerate(gates):
                key=row[0]
                if key not in todo[slug]:continue
                assert key in anchors and key not in mapping
                y=round(plans[key][2]+depth[key],4)
                row[2]=y
                selected[key]=[[*row[:8],'']]
                mapping[key]=idx
            assert set(mapping)==todo[slug]
            entry.bake_region(slug,selected,lib,Path(tmp))
            updated,patches=decode(Path(tmp)/(slug+'.bin'),True)
            # Restore source triangles before recutting, including the strips
            # left at the original floor mark. Do not touch a shared gate.
            for key,(runs,parts) in list(packets.items()):
                if any(n in mapping.values() for n,_ in parts):
                    assert all(n<0 or n in mapping.values() for n,_ in parts)
                    del packets[key]
            for key,(runs,parts) in patches.items():
                assert all(n<0 or n in mapping.values() for n,_ in packets.get(key,([],[]))[1])
                packets[key]=runs,[(mapping[updated[n][0]] if n>=0 else -1,v) for n,v in parts]
            ids={n for _,parts in packets.values() for n,_ in parts if n>=0}
            assert set(mapping.values())<=ids
            blob=encode(gates,packets)
            (dest/(slug+'.bin')).write_bytes(blob)
            record[2:]=[len(ids),len(blob)]
    (dest/'ledger.json').write_text(json.dumps(ledger,indent=1)+'\n',encoding='utf8',newline='\n')
if __name__=='__main__':build(*map(Path,sys.argv[1:]))

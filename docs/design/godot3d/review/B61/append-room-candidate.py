"""Construct ONLY the 17 new room/furniture records and their two cell-zone updates.
Input: immutable game root. Output: separate candidate root. Never writes input.
Existing seven Fogport/Crane payloads and every other source record remain byte-identical.
This is a staging utility, not authorization to mount rooms without the matching shell.
"""
import argparse,collections,hashlib,json,struct,zlib
from pathlib import Path
from math import floor
P=Path(__file__).resolve().parent
manifest=json.loads((P/'candidate/rooms-manifest.json').read_bytes())
pack=lambda x:json.dumps(x,separators=(',',':'),ensure_ascii=False).encode()
def wrapped(data):
 n,=struct.unpack_from('<I',data);return json.loads(data[4:4+n]),data[4+n:]
def encode(h,b):
 raw=pack(h);return struct.pack('<I',len(raw))+raw+b
def write(out,name,data):
 f=out/name; f.parent.mkdir(parents=True,exist_ok=True);f.write_bytes(data)
def sha(b):return hashlib.sha256(b).hexdigest()
def main(game,out):
 assert game.resolve()!=out.resolve() and not game.resolve() in out.resolve().parents
 locks=json.loads((P/'B61-manifest.json').read_bytes())['locked_production_blobs']
 def checked(name):
  b=(game/name).read_bytes(); git=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest();assert git==locks['game/'+name],('native input changed',name,git);return b
 area_path='terrain/rooms/areas.bin';area_raw=checked(area_path)
 (step,zones),zonebody=wrapped(area_raw);assert step==24
 current_zones={k:zonebody[int(v[6]):int(v[6])+int(v[7])] for k,v in zones.items()}
 replacement={}; logs=[]
 for region in manifest:
  slug=region['region']; adds=region['rooms']
  if not adds:continue
  name=f'town/interior_data/{slug}.bin'; original=checked(name);plans,body=wrapped(original)
  old_count=len(plans);old_plans=list(plans);old_ids={a[0] for a in plans}
  rdata=(P/'candidate'/f'{slug}-room.raw').read_bytes();assert sha(rdata)==region['room_sha256']
  fdata=(P/'candidate'/f'{slug}-furniture.json').read_bytes();assert sha(fdata)==region['furniture_sha256']
  rpack=zlib.compress(rdata,4); fpack=zlib.compress(fdata)
  rbody=bytearray(body);fbinname=f'town/furnish/{slug}.bin';fjson=f'town/furnish/{slug}.json'
  old_fbody=checked(fbinname);new_fbody=bytearray(old_fbody)
  fidx=json.loads(checked(fjson));old_idx=dict(fidx)
  for row in adds:
   assert row[0] not in old_ids and row[0] not in fidx
   row=list(row);row[8:11]=[len(rbody),len(rpack),len(rdata)];rbody.extend(rpack);plans.append(row)
   fidx[row[0]]=[len(new_fbody),len(fpack),len(fdata)];new_fbody.extend(fpack)
  assert plans[:old_count]==old_plans and rbody[:len(body)]==body and new_fbody[:len(old_fbody)]==old_fbody
  assert all(fidx[k]==v for k,v in old_idx.items())
  write(out,name,encode(plans,rbody));write(out,fbinname,new_fbody);write(out,fjson,pack(fidx))
  # Match tools/country/room_stream.py PAD=10, CELL=24, same corners/height formula.
  zrow=zones[slug]; orig_raw=zlib.decompress(current_zones[slug]);assert len(orig_raw)==zrow[8]
  oldrows=json.loads(orig_raw);cells={(v[0],v[1]):list(v) for v in oldrows}
  changed=set()
  for i,row in enumerate(plans[old_count:],old_count):
   x,y,z,a,b=row[1:6];corners=[(x+a*u+b*v,z+b*u-a*v)for u in row[15:18:2]for v in row[16:19:2]]
   xx,zz=zip(*corners)
   for cx in range(floor((min(xx)-10)/24), floor((max(xx)+10)/24)+1):
    for cz in range(floor((min(zz)-10)/24),floor((max(zz)+10)/24)+1):
     key=(cx,cz);changed.add(key)
     if key not in cells:cells[key]=[cx,cz,y-3,y+5+4*row[11],[]]
     cell=cells[key];cell[2]=min(cell[2],y-3);cell[3]=max(cell[3],y+5+4*row[11]);cell[4].append(i)
  rows=[v for k,v in sorted(cells.items())]
  assert all(cells[(v[0],v[1])]==v for v in oldrows if (v[0],v[1]) not in changed)
  assert all(cells[(v[0],v[1])][4][:len(v[4])]==v[4] for v in oldrows)
  raw=pack(rows);compressed=zlib.compress(raw,6)
  zone_new=[*[min(r[d] for r in rows)for d in (0,2,1)],*[max(r[d]for r in rows)for d in (0,3,1)],0,len(compressed),len(raw),len(plans)]
  if len(zrow)>10:zone_new.extend(zrow[10:])
  replacement[slug]=(zone_new,compressed)
  logs.append(dict(region=slug,old_rooms=old_count,added=len(adds),old_room_body_sha256=sha(body),old_furn_body_sha256=sha(old_fbody),affected_cells=len(changed),new_cells=len(rows)-len(oldrows),unaffected_cells=len(cells)-len(changed)))
 b=bytearray();newz={}
 for slug,old in zones.items():
  row,payload=replacement.get(slug,(list(old),current_zones[slug]))
  row=list(row);row[6]=len(b);b.extend(payload);newz[slug]=row
 assert all(bytes(b[v[6]:v[6]+v[7]])==current_zones[k] for k,v in newz.items() if k not in replacement)
 write(out,area_path,encode([step,newz],b))
 result={'staging_only':True,'areas_unaffected_zone_bytes_identical':len(zones)-len(replacement),'installed_new_room_rows':sum(x['added'] for x in logs),'regions':logs}
 print(json.dumps(result,indent=2));(out/'b61-room-check.json').write_text(json.dumps(result,indent=2))
if __name__=='__main__':
 a=argparse.ArgumentParser();a.add_argument('game',type=Path);a.add_argument('out',type=Path);q=a.parse_args();main(q.game,q.out)

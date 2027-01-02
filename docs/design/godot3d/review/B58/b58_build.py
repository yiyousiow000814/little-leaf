#!/usr/bin/env python3
"""B58 reviewed data-only conversion: preserve all unaffected packed packets.

Usage: python b58_build.py <runtime root> <740 codex root> <output root>
Input heads: #765 dc36c7c056ec, #740 b40cc1b38dc1.
This converter deliberately rejects unreviewed bank hashes and house IDs.
"""
from pathlib import Path
from copy import deepcopy
import json,struct,zlib,hashlib,sys,math
import numpy as np
R,D,O=map(Path,sys.argv[1:])
SIG=lambda b:hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()
def read(p):return json.loads(p.read_bytes())
def bank(b):
 n=int.from_bytes(b[:4],'little');return json.loads(b[4:4+n]),b[4+n:]
def pack(m,raw):
 b=json.dumps(m,separators=(',',':'),ensure_ascii=False).encode();return len(b).to_bytes(4,'little')+b+raw
def write(p,b):
 q=O/p;q.parent.mkdir(parents=True,exist_ok=True);q.write_bytes(b)
def get(p,expected):
 b=(R/p).read_bytes();assert SIG(b)==expected,(p,SIG(b),expected);return b
files={
 'park': ('97e7320773f537da272c984a357afcdf9dc9cbe4','leaf', ['456','17607'], ['小叶镇/装修/公园路.json','小叶镇/装修/站前街.json','小叶镇/装修/没有街名.json']),
 'mai': ('3e773dd2a84919bc4f38ddefe7aabcaad30baf4a','wheat',['11093','11096','11098'],['麦丘村/装修/麦丘.json','麦丘村/装修/没有街名.json']),
 'qiaotou':('9a3a2cbefbfd49fe40c5d2b8e9ed11fee91c0618','qiaotou',['11735','11738','11744'],['桥头村/装修/桥头村.json']),
 'luoyu':('014e06fea4343bf07d5b6db0eee548c93781b8b8','luoyu',['12311'],['落羽村/装修/落羽村.json'])
}
# Source boxes and exact new TV files, never redraw or recompute source UVs.
P=D/'共用/装修/东西'
data={k:v for line in read(P/'清单.json') for k,v in line['文件'].items()}
TV_SIG={
 '台_现代电视':'41022dc5d6a501e3b884f7ea83b22b2df87558da',
 '地_现代小电视和矮柜':'f6e078f29d11a0c8f03b82ec2e80fcf142e7728b',
 '地_现代电视和矮柜':'4c9a184c4ed7a5d322178f9f6e9b258e2c559303',
 '墙_现代小电视':'a800daa3dd8665c1362a3eb16086f142b332a8fd',
 '墙_现代电视':'cb2ccab9581137e657447dae6563e4e517a336ee',
}
PNG_SIG={'底':'5220d0f9dbfa747cdb356761a73beb1b1f1c96bb','权':'285f657a32393922a0b1c8333315670fc743df61'}
OLD_KEYS=['地_木壳电视','地_圆角电视和小柜']
# Exact runtime furniture records, including base indices and original transforms.
FURN_SIG={
 'leaf':('e4acd29bcfba93901a1423648f96f507354c7be9','5bc9ba3c1280a5e4125462027fe5bd57d85f339f'),
 'wheat':('2c784b5b9a7a26460e6ad6f54a527f5becbd0b15','e825ac4bb09b0275fb703419ed060451305a2d16'),
 'qiaotou':('ef1129ac8ee36c176a5e8842e85370597eec8e96','1ab542dfc4d70964da24ebf528b88ea7ce7fa14b'),
}
FIT_TURNS={
 ('leaf','456'):[(1,'扶手椅_A@叶',-3.2,0,-2.,0),(2,'扶手椅_C@叶',-2.,0,-2.,0)],
 ('wheat','11093'):[(8,'扶手椅_A@麦',-.795,0,-2.55,-1.5707963)],
 ('qiaotou','11735'):[(23,'扶手椅_C@眠',2.75,0,-3.4,3.1415927)],
 ('qiaotou','11738'):[(9,'扶手椅_A@眠',-.3,0,-2.6,3.1415927)],
 ('qiaotou','11744'):[(13,'扶手椅_A@眠',-.65,0,-4.8,3.1415927)],
}
class Library:
 def __init__(self,raw,models):
  self.raw=bytearray(raw);self.models=models;self.memo={};self.details={}
 def store(self,b):
  sha=hashlib.sha256(b).digest()
  if sha in self.memo:return list(self.memo[sha])
  z=zlib.compress(b,6);span=[len(self.raw),len(z),len(b)];self.raw.extend(z);self.memo[sha]=span
  return list(span)
 def add(self,key):
  if key in self.details:return
  src=(P/(key+'.glb')).read_bytes();assert SIG(src)==TV_SIG[key]
  l=int.from_bytes(src[12:16],'little');j=json.loads(src[20:20+l])
  assert all(set(n)<= {'name','mesh'} for n in j['nodes'])
  def view(i):
   v=j['bufferViews'][i];offset=l+28+v.get('byteOffset',0);return src[offset:offset+v['byteLength']]
  def arr(i):
   q=j['accessors'][i];assert not q.get('byteOffset');n={'VEC4':4,'VEC3':3,'VEC2':2,'SCALAR':1}[q['type']]*{5126:4,5123:2}[q['componentType']]
   assert j['bufferViews'][q['bufferView']].get('byteStride',n)==n
   return view(q['bufferView'])[:n*q['count']]
  detail={};body=[];screens={};atlas=set();full=0
  for n in j['nodes']:
   parts=[];num=0
   for prim in j['meshes'][n['mesh']]['primitives']:
    attrs=prim['attributes'];mat=j['materials'][prim['material']];name=mat['name'];pbr=mat['pbrMetallicRoughness']
    assert j['accessors'][prim['indices']]['componentType']==5123
    ids=np.frombuffer(arr(prim['indices']),'<u2').reshape((-1,3))
    num+=len(ids);order=ids[:,::-1].astype('<i4').tobytes()
    vc=b''
    if 'COLOR_0' in attrs:
     color=j['accessors'][attrs['COLOR_0']];raw=arr(attrs['COLOR_0'])
     if color['componentType']==5123:
      assert color['type']=='VEC4' and color.get('normalized') is True
      vc=(np.frombuffer(raw,'<u2').astype('<f4')/np.float32(65535.)).tobytes()
     else:
      assert color['componentType']==5126
      rgb=np.frombuffer(raw,'<f4')
      if color['type']=='VEC4':vc=raw
      else:
       assert color['type']=='VEC3';rgb=rgb.reshape((-1,3));vc=np.column_stack((rgb,np.ones(len(rgb),'<f4'))).tobytes()
    tex=[]
    if 'baseColorTexture' in pbr:
     im=j['textures'][pbr['baseColorTexture']['index']]['source'];img=view(j['images'][im]['bufferView']);tex.append(self.store(img))
     if n['name'].startswith('屏幕_'):atlas.add(hashlib.sha256(img).hexdigest())
    if name.startswith('换图_'):
     for suffix in ['底','权']:
      png=(P/(key+'_'+name.split('_')[1]+'_'+suffix+'.png')).read_bytes();assert SIG(png)==PNG_SIG[suffix];tex.append(self.store(png))
    parts.append([name,pbr['roughnessFactor'],pbr['metallicFactor'],pbr.get('baseColorFactor',[1]*4)[3],tex,self.store(arr(attrs['POSITION'])),self.store(arr(attrs['NORMAL'])),self.store(arr(attrs['TEXCOORD_0'])),self.store(vc) if vc else [],self.store(order)])
   full+=num;detail[n['name']]={'triangles':num,'parts':len(parts)}
   if n['name'].startswith('屏幕_'):
    state=0 if n['name']=='屏幕_关' else int(n['name'].split('_')[-1]);assert state not in screens and num==2 and len(parts)==1
    screens[state]=parts
   else:body+=parts
  assert full==data[key]['三角'] and sorted(screens)==list(range(7)) and len(atlas)==1
  for state in range(7):
   tag=key+'#screen_'+str(state);assert tag not in self.models
   self.models[tag]=deepcopy(body+screens[state])
  self.details[key]={'nodes':detail,'source_triangles':full,'variant_triangles':full-12,'one_atlas_sha256':next(iter(atlas)),'source_git_blob':SIG(src)}
 def compact(self,m):
  # Preserve each necessary compressed source packet exactly. Old unreferenced
  # TV entries and their unreachable data disappear; craft/quill packets remain.
  refs=[]
  for parts in m['models'].values():
   for row in parts:
    refs += row[4]+[sp for sp in row[5:10] if sp]
  refs+=list(m['walls'].values())+[pl['payload'] for pl in m['plans'].values()]
  refs += [x[2] for x in m.get('craft',{}).values()]+list(m.get('quills',[]))
  assert set(m)<= {'models','walls','plans','craft','quills'}
  unique=sorted(set(tuple(r) for r in refs));out=bytearray();remap={}
  last=0
  for a,n,l in unique:
   assert a>=last and a+n<=len(self.raw);last=a+n
   raw=bytes(self.raw[a:a+n]);assert len(zlib.decompress(raw))==l
   remap[(a,n,l)]=len(out);out.extend(raw)
  # refs may refer to the same Python list; change each actual object once.
  seen=set()
  for sp in refs:
   if id(sp) in seen:continue
   seen.add(id(sp));sp[0]=remap[tuple(sp)]
  # All retained records copied verbatim; no re-encoding dependency packets.
  return bytes(out)

report={'reviewed_houses':[],'screen_models':{},'furniture':{},'held':['17604','11091','11737','17451','17654'],'retained_original_flat':['17449']}
turn_updates={}
for name,(sig,region,ids,paths) in files.items():
 p=Path('game/terrain/rooms/decor')/(name+'.bin')
 old_bank=get(p,sig);m,raw=bank(old_bank)
 source={str(r['编号']):r for path in paths for r in read(D/path)}
 lib=Library(raw,m['models'])
 for h in ids:
  plan=m['plans'][h]
  room=[r for r in source[h]['房间'] if any(q[0] in TV_SIG for q in r['东西'])]
  assert len(room)==1
  room=room[0];new=[q for q in room['东西'] if q[0] in TV_SIG]
  assert len(new)==1
  key,x,v,base,angle,code,opts=new[0];state=opts['画面'];assert isinstance(state,int) and 0<=state<=6
  oldtv=[(i,x) for i,x in enumerate(plan['items']) if x[0] in OLD_KEYS]
  assert len(oldtv)==1
  i,prev=oldtv[0]
  # Old TV was floor-mounted in that exact room. Newly authored local base offset is measured from its floor.
  floor=prev[2]
  a,b,c,e=room['范围']
  assert a<=x<=c and b<=v<=e and room['层']>=1
  lib.add(key)
  newitem=[key+'#screen_'+str(state),x,floor+base,-v,angle,code,data[key]['盒'] if key.startswith('地_') else []]
  plan['items'][i]=newitem
  turns=[]
  for t in room.get('转椅子',[]):
   a,b,c,e=t['范围'];ox,ov=(a+c)/2,(b+e)/2
   nx,nv=t['心'];nyaw=t['朝']+90.
   repl=[q for q in room.get('换椅子',[]) if q['拿掉']==t['椅子'] and q['范围']==t['范围']]
   if repl:
    assert len(repl)==1 and h=='456'
    pair=[(j,q) for j,q in enumerate(plan['items']) if q[0]==repl[0]['换成'] and math.dist(q[1:4],[ox,floor,-ov])<.01]
    assert len(pair)==1
    j,q=pair[0];before=deepcopy(q);q[1]=nx;q[3]=-nv;q[4]=nyaw
    assert sum(math.dist(pos,[ox,floor,-ov])<.01 for pos in plan['replace'])==1
    turns.append({'old_replaced_model':t['椅子'],'retained_replace':True,'old':before,'new':deepcopy(q)})
   else:
    found=[(idx,old) for idx,*old in FIT_TURNS[(region,h)] if old[0]==t['椅子'] and math.dist(old[1:4],[ox,floor,-ov])<.015]
    assert len(found)==1
    idx,old=found[0];now=list(old);now[1]=nx;now[3]=-nv;now[4]=round(math.radians(nyaw),7)
    turn_updates.setdefault(region,{}).setdefault(h,[]).append((idx,old,now))
    turns.append({'index':idx,'old':old,'new':now})
  report['reviewed_houses'].append({'region':region,'house':h,'room':room['名'],'layer':room['层'],'range':room['范围'],'old':prev,'new':newitem,'screen_state':state,'turns':turns})
 active={q[0] for plan in m['plans'].values() for q in plan['items']}
 for k in OLD_KEYS:
  if k not in active:m['models'].pop(k,None)
 out=pack(m,lib.compact(m));write(p,out)
 report['screen_models'][name]=lib.details
 report.setdefault('files',{})[str(p)]={'old_git_blob':sig,'candidate_git_blob':SIG(out),'bytes':len(out),'old_bytes':len(old_bank)}
 # Decode unaffected plan payload and literal items; old/new span offsets are not the same.
 oldm,oldraw=bank(old_bank);newm,newraw=bank(out)
 for hid,pl in oldm['plans'].items():
  if hid not in ids:
   before,after=deepcopy(pl),deepcopy(newm['plans'][hid]);a=before.pop('payload');b=after.pop('payload')
   assert before==after and oldraw[a[0]:a[0]+a[1]]==newraw[b[0]:b[0]+b[1]]
 for k,parts in oldm['models'].items():
  if k in OLD_KEYS and k not in newm['models']:continue
  after=newm['models'][k]
  assert len(parts)==len(after)
  for a,b in zip(parts,after):
   assert a[:4]==b[:4] and len(a[4])==len(b[4])
   for aa,bb in zip(a[4]+a[5:],b[4]+b[5:]):
    if not aa:assert not bb;continue
    assert oldraw[aa[0]:aa[0]+aa[1]]==newraw[bb[0]:bb[0]+bb[1]]
for region,changes in turn_updates.items():
 p=Path('game/town/furnish')/(region+'.json');bp=p.with_suffix('.bin')
 j,b=FURN_SIG[region];old_idx=get(p,j);raw=get(bp,b);idx=json.loads(old_idx)
 records=sorted(idx.items(),key=lambda item:item[1][0]);out=bytearray();previous_end=0
 for hid,(a,n,l) in records:
  assert a==previous_end;previous_end=a+n
  packet=raw[a:a+n];assert len(zlib.decompress(packet))==l
  if hid in changes:
   orig=json.loads(zlib.decompress(packet));after=deepcopy(orig)
   for k,old,new in changes[hid]:
    assert after[0][k]==old,(hid,k,old,after[0][k])
    after[0][k]=new
   data=json.dumps(after,separators=(',',':'),ensure_ascii=False).encode();packet=zlib.compress(data,6);l=len(data)
   report['furniture'][region+'/'+hid]={'old_slots':len(orig[0]),'new_slots':len(after[0]),'changes':changes[hid]}
  idx[hid]=[len(out),len(packet),l];out.extend(packet)
 assert previous_end==len(raw)
 new_idx=json.dumps(idx,separators=(',',':'),ensure_ascii=False).encode()+b'\n'
 write(p,new_idx);write(bp,bytes(out))
 for file,oldblob,buff in [(p,j,new_idx),(bp,b,out)]:
  report['files'][str(file)]={'old_git_blob':oldblob,'candidate_git_blob':SIG(buff),'bytes':len(buff)}
 for h,a in json.loads(old_idx).items():
  if h not in changes:
   k,n,l=idx[h];assert raw[a[0]:a[0]+a[1]]==out[k:k+n]
assert len(report['reviewed_houses'])==9
assert sum(len(r['turns']) for r in report['reviewed_houses'])==7
(O/'b58-candidate-manifest.json').write_text(json.dumps(report,ensure_ascii=False,indent=2))
print('B58 staged houses',len(report['reviewed_houses']),'chair turns',sum(len(r['turns']) for r in report['reviewed_houses']),'changed data files',len(report['files']))
for k,v in report['files'].items():print(k,v)

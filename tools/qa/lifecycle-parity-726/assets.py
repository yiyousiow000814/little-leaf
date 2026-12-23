"""Host only. Read one digest-pinned ZIP member, never download the full templates archive."""
import gzip,hashlib,http.client,io,posixpath,re,ssl,urllib.parse,zipfile
from pathlib import Path
from hashlib import sha256 as _hash
def require(x,*_):
 if not x:raise ValueError("HOLD")
def sha256(x):return _hash(x).hexdigest()
OUTER='https://github.com/godotengine/godot-builds/releases/download/4.6.3-stable/Godot_v4.6.3-stable_export_templates.tpz'
OUTER_LEN=1255918323
INNER='templates/web_release.zip'
INNER_LEN=9567847
INNER_SHA='1541239534dea19428f7c65bf94e89b2c95e45bdcde92989fd36f46ba85d3bcd'
WASM_SHA='e1196d01376a0bf8cff0fe96c9304c19ecdfd98269dae06c99f5d043914e4a07'
WASM_LEN=37024354
CAP=10*1024*1024
def parse_response(status,headers,start,end,total):
 expected=f'bytes {start}-{end}/{total}'
 require(status==206 and headers.get('Content-Range')==expected and headers.get('Content-Length')==str(end-start+1) and headers.get('Content-Encoding','identity')=='identity','unbounded or changed byte range')
def ranged(start,end,total,budget):
 u=OUTER
 for i in range(3):
  p=urllib.parse.urlsplit(u)
  require(p.scheme=='https' and p.hostname in ('github.com','release-assets.githubusercontent.com') and not p.username and not p.password and p.port in (None,443) and not p.fragment)
  c=http.client.HTTPSConnection(p.hostname,timeout=budget.cap(15),context=ssl.create_default_context())
  try:
   budget.cap(15) # check again immediately before each request, including redirects
   c.request('GET',p.path+('?'+p.query if p.query else ''),headers={'Range':f'bytes={start}-{end}','Accept-Encoding':'identity','User-Agent':'LittleLeaf-qualified-synthetic-715'})
   r=c.getresponse()
   if r.status in (301,302,303,307,308):
    require(i<2 and r.getheader('Location') is not None);u=urllib.parse.urljoin(u,r.getheader('Location'));continue
   parse_response(r.status,r.headers,start,end,total)
   b=r.read(end-start+2);require(len(b)==end-start+1);return b
  finally:c.close()
 raise ValueError('redirect')
class Window(io.RawIOBase):
 def __init__(self,size,fetch):
  self.size=size;self.pos=self.count=self.total=0;self.fetch=fetch
 def seekable(self):return True
 def readable(self):return True
 def tell(self):return self.pos
 def seek(self,n,whence=0):
  pos=(0,self.pos,self.size)[whence]+n
  if pos<0:raise OSError('seek before beginning')
  require(pos<=self.size);self.pos=pos;return pos
 def read(self,n=-1):
  n=self.size-self.pos if n<0 else min(n,self.size-self.pos)
  if not n:return b''
  require(self.count<16 and self.total+n<=CAP);self.count+=1;self.total+=n
  b=self.fetch(self.pos,self.pos+n-1,self.size);require(len(b)==n)
  self.pos+=n;return b
def transfer(f,inner=INNER,size=INNER_LEN,digest=INNER_SHA):
 with zipfile.ZipFile(f) as z:
  rows=[q for q in z.infolist() if q.filename==inner];require(len(rows)==1);q=rows[0]
  require(not q.is_dir() and q.file_size==size and 0<q.compress_size<=CAP and q.compress_type in (zipfile.ZIP_STORED,zipfile.ZIP_DEFLATED) and not(q.flag_bits&1))
  with z.open(q) as h:b=h.read(size+1)
  require(len(b)==size and sha256(b)==digest);return b
def expand(raw,root):
 require(len(raw)==INNER_LEN and sha256(raw)==INNER_SHA)
 # File names of the official template; native qualifications do not assert availability on a hosted runner.
 names={'godot.js':'game.js','godot.wasm':'game.wasm','godot.audio.worklet.js':'game.audio.worklet.js','godot.audio.position.worklet.js':'game.audio.position.worklet.js'}
 with zipfile.ZipFile(io.BytesIO(raw)) as z:
  for src,dst in names.items():
   rows=[x for x in z.infolist() if x.filename==src];require(len(rows)==1);q=rows[0]
   require(0<q.file_size<=(WASM_LEN if src.endswith('.wasm') else 8*1024*1024) and not q.is_dir() and not q.flag_bits&1)
   with z.open(q) as h:b=h.read(q.file_size+1)
   require(len(b)==q.file_size)
   if src.endswith('.wasm'):require(len(b)==WASM_LEN and sha256(b)==WASM_SHA)
   (root/dst).write_bytes(b)
def site_inputs(root,site,descriptor):
 for kind,ext in [('pack','pck'),('html','html'),('png','png')]:
  p=root/('game.'+ext+'.gz');d=descriptor['fixed_site'][kind];z=d['compressed_descriptor']
  require(p.is_file() and not p.is_symlink() and 0<p.stat().st_size==z['bytes']<=d['compressed_limit']<=2097152)
  require(sha256(p.read_bytes())==z['sha256'] and 0<d['bytes']<=d['raw_limit']<=2097152)
  with gzip.open(p,'rb') as f:b=f.read(d['bytes']+1)
  require(len(b)==d['bytes'] and sha256(b)==d['sha256'])
  (site/('game.'+ext)).write_bytes(b)

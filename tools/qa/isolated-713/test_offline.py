import copy,hashlib,json,unittest
from pathlib import Path
from host import desc,select,inspect_caps,INDEX,IMAGE
class Tests(unittest.TestCase):
 def test_manifest(self):
  raw=b'{"manifests":[]}'
  eq='sha256:'+hashlib.sha256(raw).hexdigest()
  self.assertEqual(desc(raw+b'\n',eq),{'manifests':[]})
  for s in [b'{}',raw+b'  ']:
   with self.assertRaises(ValueError):desc(s,eq)
  m={'platform':{'os':'linux','architecture':'amd64'},'digest':'sha256:'+'0'*64}
  self.assertEqual(select({'manifests':[m]}),m['digest'])
  for a in ([],[m,m],[dict(m,digest='tag')],[dict(m,platform={'os':'linux','architecture':'arm64'})]):
   with self.assertRaises(ValueError):select({'manifests':a})
 def test_container(self):
  h=dict(NetworkMode='none',IpcMode='private',PidMode='',CgroupnsMode='private',ReadonlyRootfs=True,Privileged=False,CapDrop=['ALL'],SecurityOpt=['no-new-privileges=true'],RestartPolicy={'Name':'no'},PidsLimit=128,Tmpfs={'/tmp':'rw'})
  src={'/qa/blank.cjs':Path('/fixed/blank.cjs'),'/opt/google/chrome':Path('/fixed/chrome')}
  root=dict(Image='image',Config={'User':'1000:1000'},HostConfig=h,Mounts=[dict(Type='bind',RW=False,Source=str(v),Destination=k) for k,v in src.items()])
  check=lambda x:inspect_caps(x,'image',src,'1000:1000')
  check(root)
  for k,v in [('NetworkMode','bridge'),('IpcMode','host'),('PidMode','host'),('CgroupnsMode','host'),('ReadonlyRootfs',False),('Privileged',True),('CapAdd',['SYS_ADMIN']),('CapDrop',[]),('SecurityOpt',['seccomp=unconfined']),('PortBindings',{'9222/tcp':{}}),('Devices',[{}]),('PidsLimit',-1),('Tmpfs',{'/tmp':'rw','/extra':'rw'})]:
   with self.subTest(k):
    with self.assertRaises(ValueError):check(dict(root,HostConfig=dict(h,**{k:v})))
  for r in [dict(root,Config={'User':'0'}),dict(root,Image='mutated'),dict(root,Mounts=[]),dict(root,Mounts=root['Mounts']+[dict(Type='volume',Destination='/extra')]),dict(root,Mounts=[dict(q,RW=True) for q in root['Mounts']])]:
   with self.assertRaises((ValueError,KeyError)):check(r)
if __name__=='__main__':unittest.main()

from live575 import *
from test_integrity import enforce
root=base/'live577'
x=enforce(*(root/('v2-'+k) for k in 'mwrf'),json.loads((base/'witnesses.json').read_text())['live577/v2-r'])
print(x)
print(read(root/'v2-m')['supervision']['source'])
for device in ('win','sw','web'):
 for scene in ('GZ','GLZ','W104Z'):
  before=base/'live575'/(device+'-'+scene+'-a')
  after=base/'live575'/(device+'-planes_'+scene+'-a')
  if not (after/'result.json').exists() or not (before/'result.json').exists():continue
  print(device,scene)
  try:compare(before,after)
  except Exception:raise

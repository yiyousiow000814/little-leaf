from pathlib import Path
import sys,zipfile,hashlib
path=Path(sys.argv[1])
out=Path(sys.argv[2])
assert hashlib.sha256(path.read_bytes()).hexdigest()=="a69c732ffb24891982a047ebc4604a0d69e6c12b9d56164933b5b9aa7383b04c"
out.mkdir(parents=True,exist_ok=True)
with zipfile.ZipFile(path) as p,zipfile.ZipFile(out/'check.zip','w',zipfile.ZIP_DEFLATED) as target:
 for f in p.namelist():
  if f=='terrain/places/village_survey.gd':continue
  if f=='terrain/places/main.gd':
   b=Path('game',f).read_bytes()
   old=b'["11082","11084","11051","11090"]'
   assert b.count(old)==1 and b'b14_star_tables' in b
   b=b.replace(old,old[:-1]+b',"11059"]')
  else:b=p.read(f)
  target.writestr(f,b)
print('pack',hashlib.sha256(path.read_bytes()).hexdigest(),flush=True)

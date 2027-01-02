# python3 grid.py out.png cols w h '[[x,y,k],..]'
import json,subprocess,sys,glob,os
from PIL import Image
out,c,w,h,L=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4]),json.loads(sys.argv[5])
[os.remove(f) for f in glob.glob('/tmp/h/s_y*.png')]
r=subprocess.run(['node','/tmp/h/view.js',json.dumps([[f'y{i}',*l,w,h] for i,l in enumerate(L)])],capture_output=True,text=True,cwd='/tmp/h');print(r.stdout.count(' ms'),[l for l in r.stdout.split('\n') if 'ERR' in l or 'LOG' in l][:5])
I=Image.new('RGB',(c*(w+4),-(-len(L)//c)*(h+4)))
for i in range(len(L)): I.paste(Image.open(f'/tmp/h/s_y{i}.png').convert('RGB'),((i%c)*(w+4),(i//c)*(h+4)))
I.save(out)

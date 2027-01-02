import json,subprocess,sys,glob,os
[os.remove(f) for f in glob.glob('s_y*.png')]
from PIL import Image
L=json.loads(sys.argv[2]);out=sys.argv[1]
print(subprocess.run(['node','view.js',json.dumps([[f'y{i}',*l,800,560] for i,l in enumerate(L)])],capture_output=True,text=True).stdout.count('ms'))
I=Image.new('RGB',(1604,-(-len(L)//2)*564))
for i in range(len(L)): I.paste(Image.open(f's_y{i}.png'),((i%2)*804,(i//2)*564))
I.save(out)

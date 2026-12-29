import json,subprocess,os
from PIL import Image
i=json.load(open('/tmp/cw/info.json'));K=list(i)
for a in range(0,len(K),6):
    k=K[a:a+6]
    subprocess.run(['python3','-W','ignore','/tmp/x/gridh.py','/tmp/cw/g.png','1','1204','1204',json.dumps([[ (ord(n[0])-65)*2004+1002,(int(n[1])-1)*2004+1002,.6] for n in k])],capture_output=True)
    I=Image.open('/tmp/cw/g.png').convert('RGB')
    for j,n in enumerate(k): I.crop((0,j*1208,1204,j*1208+1204)).save(f'/tmp/cw/out/城外/格子/{n}/俯视图.jpg',quality=80)
    print(k,flush=True)
print('PICS OK')

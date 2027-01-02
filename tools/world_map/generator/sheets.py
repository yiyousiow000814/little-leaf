import json,subprocess,sys
S=json.load(open('spots.json'));Z={'斑马线':5,'路上桥':4,'步道接铺面':5}
for i,(k,v) in enumerate(S.items()):
    if len(sys.argv)>1 and str(i) not in sys.argv[1:]: continue
    print(i,k,len(v),subprocess.run(['python3','grid.py',f'sh{i}.png','6','320','256',json.dumps([[x,y,Z.get(k,4.5)] for x,y in v])],capture_output=True,text=True).stdout.strip())

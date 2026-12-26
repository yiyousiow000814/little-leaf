import json,sys,subprocess
D=json.load(open('poi.json'));k=float(sys.argv[2]);L=[[*D[n],k] for n in sys.argv[3:]]
subprocess.run(['python3','sh2.py',sys.argv[1],json.dumps(L)])

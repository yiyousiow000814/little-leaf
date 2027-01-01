import json,sys
sys.argv=['x'];out={}
import importlib,shell
for m in(sys.stdin.read().split()):
    importlib.import_module(m);W=shell
    for r,(a,b,c,d) in W.ROOMS.items():out[r]=dict(box=[a,b,c,d],win=[[k,*v] for k,v in W.WIN.items() if (v[0] in'SN' and a-.1<v[1]<c+.1 and abs((b if v[0]=='S' else d)-W.SIDE[v[0]][0])<.5) or (v[0] in'WE' and b-.1<v[1]<d+.1 and abs((a if v[0]=='W' else c)-W.SIDE[v[0]][0])<.5)])
json.dump(out,open('/室内/gd/win_'+m+'.json','w'),ensure_ascii=False);print(m,{k:[w[0] for w in v['win']] for k,v in out.items()})

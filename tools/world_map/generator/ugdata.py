# the plan below ground for the game: site/under.json -> gamedata/地下管线.json
import json
J=json.load(open('/tmp/h/site/under.json'));K=dict(w='自来水',s='污水',e='电缆',r='雨水')
def dec(c):
    o=[];x=y=0
    for i in range(0,len(c),2): x+=c[i];y+=c[i+1];o.append([x/10,y/10])
    return o
E=[]
for i,e in enumerate(J['e']):
    P=[{'种类':K.get(k,k),('电压千伏' if k=='e' else '粗细毫米'):v[0],'流向':'沿线' if v[1] else '反向','用量':v[2],'去处或来处':J['n'][v[3]],'起点深度':v[4]/10,'终点深度':v[5]/10} for k,v in e[3].items()]
    if P: E.append({'id':i,'线':dec(e[0]),'路宽':e[1],'位置':['路面下','桥身里','地面下'][e[2]],'管线':P})
S=lambda b:[n for q,n in((1,'水'),(2,'污水'),(4,'电')) if b&q]
json.dump({'说明':'单位都是米（粗细是毫米）。深度从路面往下算。管线跟着路走，「接到第几段」是「管线」里的 id，房子编号和「房子.geojson」一样。去处或来处：自来水和电写的是从哪里来，污水和雨水写的是流到哪里去。','管线':E,
 '房子':[{'房子':h[4+1],'从':[h[0]/10,h[1]/10],'接到第几段':h[2],'接了':S(h[4])} for h in J['h']],
 '自己解决水电的房子':[{'房子':o[3],'x':o[0],'y':o[1],'还是接了':S(o[2])} for o in J['o']],
 '污水泵站':[{'x':p[0],'y':p[1],'深':p[2]/10} for p in J['p']]},open('/tmp/h/gamedata/地下管线.json','w'),ensure_ascii=False,separators=(',',':'))
import os;print('地下管线',len(E),os.path.getsize('/tmp/h/gamedata/地下管线.json')//1024,'KB')

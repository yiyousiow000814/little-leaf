import pickle,json,math
s=pickle.load(open('/tmp/bt/sites51.pkl','rb'))[0];out=[]
ST={'枫林城':'wood','樱花小镇':'wood','白鹤城':'wood','灯河港':'wood','长桥镇':'city','星川':'city','小叶镇':'town','森林小镇':'green','欧洲旧城区':'stone','海边小镇':'sea','沙漠绿洲':'sand','雪山村庄':'snow','雪笠村':'snow'}
for q in s:
    if q['lev']>5: q['lev']=5
    if q['md'] and q['lev']<2: q['lev']=1 if not q['nh'] else 2
    if q['size'][0]*q['size'][1]<1100 and q.get('kd') not in('ug',): q['lev']=1
    out.append(dict(kd=q.get('kd') or ('deck' if q['lev']>1 else 'lot'),hall=q.get('hall'),x=round(float(q['x']),2),y=round(float(q['y']),2),t=[float(z) for z in q['t']],n=[float(z) for z in q['n']],size=list(q['size']),lev=int(q['lev']),need=int(q['need']),who={k:int(v) for k,v in q['who'].items()},reg=q['reg'],off=float(q['off']),st=ST.get(q['reg'],'town'),sl=round(q['sl'],1)))
json.dump(out,open('/tmp/h/sites51.json','w'),ensure_ascii=False);print(len(out))

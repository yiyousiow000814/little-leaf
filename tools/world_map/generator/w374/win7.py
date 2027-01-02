import json,shutil,os,glob
S='/mnt/project-files/story/小叶镇住家/给Codex/';C='/home/user/little-leaf/docs/design/world/codex/小叶镇/'
h=C+'房子设计/房子/没有街名.json';raw=open(h).read();N=json.loads(raw);J={r['编号']:r for r in json.load(open(S+'七栋新窗.json'))};log=[]
for r in N:
    j=J.get(r['编号'])
    if not j:continue
    o=r['外观'];sc=o.get('窗板颜色') or r['外观'].get('门颜色');w=[]
    for x in j['窗']:
        q={k:x[k] for k in('层','面','中','底','宽','高')};q['式']='白框十字窗'
        if x['块']:q['块']=x['块']
        q['间']=x['间']
        if x['并']>1:q['并']=x['并']
        if x['窗板']:q['窗板']=sc
        for k in('花箱','窗楣','小雨棚'):
            if x[k]:q[k]=1
        w.append(q)
    log.append((r['编号'],len(o['窗']),len(w),sc));o['窗']=w;o['山墙窗']=[dict((o['山墙窗'] or [{}])[0],**z) for z in j['山墙窗']]
    r['窗和大门看']='小叶镇/南巷七栋/说明.md'
    for m in j['挪动的家具']:
        c=[f for L in r['里面'] if L['层']==m['层'] for R_ in L['房间'] for f in R_['家具'] if f['东西']==m['东西'] and abs(f['范围'][0]-m['原来左边'])<.06];assert len(c)==1,(r['编号'],m,len(c));c[0]['范围']=m['新范围']
    if r['编号']==1048:
        r.pop('先不要做',None);r['位置']['门面正中']=[8919.82,7230.62];r['门面在 v']=3.6;r['说明_前段缩短']='前面窄的那段缩短 3.6 米。u、v 还是从旧的门面正中算起，所以现在的门面在 v = 3.6，大门在那里；v 小于 3.6 的地方是自家的门前地。没有车库。'
        for L in j['房间']:
            t=next(x for x in r['里面'] if x['层']==L['层']);print('keys',list(t));old={R_['名']:R_ for R_ in t['房间']}
            for R_ in L['房间']:
                for k,v in old.get(R_['名'],{}).items():
                    if k in('类','窗帘','镜头') and k not in R_:R_[k]=v
            for k in('房间','隔墙','内门'):print(k,k in t);t[k]=L[k]
open(h,'w').write(json.dumps(N,ensure_ascii=False,separators=None if '": ' in raw[:80] else (',',':')));print(log)
d=C+'装修/没有街名.json';raw=open(d).read();N=json.loads(raw)
for r in N:
    if r['编号']==1048:r['房间']=[x for x in r['房间'] if x['名'] in('厨房和饭桌','楼梯口')];r['说明']='前段缩短以后房间重排了，别的房间先只放房子数据里的家具。'
open(d,'w').write(json.dumps(N,ensure_ascii=False,separators=None if '": ' in raw[:80] else (',',':')))
T=C+'南巷七栋/';shutil.copytree(S,T,dirs_exist_ok=True)
s=open(T+'说明.md').read();s=s.replace('用 `story/路灯/第二版/模型/小叶镇_大街_高.glb`','用[路灯](../../共用/路灯/)里小叶镇大街的那一款');open(T+'说明.md','w').write(s)

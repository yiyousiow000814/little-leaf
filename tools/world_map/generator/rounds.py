# the morning rounds of the rubbish trucks (exec'd in final.py after net.py): who is collected when, and by which road
if 'WST' in globals() and WST:
    _ALL={};_TRK17=[]
    for _mn,_who9 in(('总收集站','初晴'),('眠风分拣场','眠风')):
     _M9=next((w for w in WST if w['n']==_mn),None)
     if _M9:
         q0=_RN.snap(*_M9['g'],400);S9=[]
         for w in WST:
             if w is _M9 or w['n'] in('云端城市','椰影岛','贝壳岛','总收集站','眠风分拣场'): continue
             if _who9!=('热带群岛' if w['n']=='热带岛屿' else '眠风' if w['x']>19900 else '初晴'): continue
             q=_RN.snap(*w['g'],260)
             if q: a=math.atan2(w['y']-_M9['y'],w['x']-_M9['x']);S9.append((w,q,a))
         _dc={}
         def _lg(a,b):
             k=(a,b)
             if k not in _dc: r=_RN.way(a,b);_dc[k]=LineString(r[0]).length if r and len(r[0])>1 else 1e6
             return _dc[k]
         left=[s for s in S9 if _lg(q0,s[1])<9e5];RND=[]
         for s in S9:
             if s not in left: print('rubbish: no road to',s[0]['n'])
         while left:                          # start with the farthest place, pick up what lies on the way back
             cur=max(left,key=lambda s:_lg(q0,s[1]));T=[cur];left.remove(cur);km=_lg(q0,cur[1])
             while left and len(T)<6:
                 h=_lg(cur[1],q0);c=min(left,key=lambda s:_lg(cur[1],s[1])+_lg(s[1],q0));ex=_lg(cur[1],c[1])+_lg(c[1],q0)-h
                 if ex>2600: break
                 T.append(c);left.remove(c);cur=c
             RND.append(T)
         for T in RND:
             for a_,b_ in zip([q0]+[s_[1] for s_ in T],[s_[1] for s_ in T]+[q0]): w_=_RN.way(a_,b_);_TRK17.append(list(w_[0])) if w_ else 0
         out=[];V=34
         for i,T in enumerate(sorted(RND,key=lambda T:-_lg(q0,T[0][1])),1):
             t=5*60+(i-1)%3*10;m=0;p=q0;L=[];d=_lg(q0,T[0][1]);st=[]
             for w,q,_ in T: d=_lg(p,q);m+=d;t+=d/1000/V*60;st.append({'地方':w['n'],'x':round(w['x']),'y':round(w['y']),'到达':_hm(t),'停留分钟':12});t+=12;p=q
             d=_lg(p,q0);m+=d;t+=d/1000/V*60;out.append({'车次':i,'出发':_hm(5*60+(i-1)%3*10),'收集点':st,'回到总收集站':_hm(t),'公里':round(m/1000,1)})
         _ALL[_who9]={'总收集站':{'名字':_mn,'x':round(_M9['x']),'y':round(_M9['y'])},'车次':out}
         print('rubbish rounds',len(out),[(o['车次'],[s['地方']+s['到达'] for s in o['收集点']],o['回到总收集站'],o['公里']) for o in out])
    json.dump({'说明':'每天早上收一次。每户人家门口都有一个垃圾桶，这是设定，地图上不画出来。住户在早上六点以前把桶放好，清洁工先收到本地垃圾站，再由垃圾车送去总收集站。初晴和眠风各有自己的总收集站。两处都是先修、再分类，果皮和落叶堆成肥，最后剩下的才烧掉，热气用来烧热水。眠风分拣场的热水送去旁边的余温澡堂。云端城市的垃圾装密封箱，跟第一班货缆下山，在雪山村庄换车。精灵森林自己堆肥，每个月只有一车东西送到雾松哨。热带群岛的垃圾先坐平底船集中到椰风垃圾站，每星期一坐货船去初晴的总收集站。',
     **_ALL,'不走公路的收集点':['云端城市','椰影岛','贝壳岛','椰风垃圾站']},open('/tmp/h/rounds.json','w'),ensure_ascii=False,indent=1)

import pickle as _pk17;_pk17.dump(_TRK17,open('/tmp/h/truck.pkl','wb'))

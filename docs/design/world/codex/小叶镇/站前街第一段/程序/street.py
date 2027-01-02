import json,numpy as np,os
T={h['编号']:h for h in json.load(open('twelve.json'))};F=json.load(open('floors.json'));S=json.load(open('style.json'));sd=json.load(open('sd.json'));tr=json.load(open('trees2.json'))
FIRST={17655:'炭炉上的铁壶、一排素色茶罐，后墙一格一罐',17654:'三层斜木架的面包，后面一口有火的砖炉',17653:'三箱果子朝街斜放，上面挂香蕉和葡萄；门口一辆两轮木车，橙子和苹果堆成山',17652:'一辆夹在修理架上的单车；门口木车架里两辆修好的',17651:'一层比一层高的盆栽和小树；门口靠墙一排大盆，一条矮长凳放小盆',17657:'三只人台：红长裙、蓝大衣、衬衫配半裙；门右边一条挂衣杆',17656:'两扇窗都是菜箱，窗顶挂洋葱辫和蒜辫；门口矮台两箱菜，两只藤篮，四只南瓜',17448:'窗打开，蒸笼冒着热气',17449:'一球一球的毛线、挂着的织毯和织布机',17450:'三级木台上的鲜花，一桶一种；门口两级小台九桶花和两盆绣球',17451:'正中一只大玻璃瓶，两边白瓷罐隔得一样开；后面一墙小抽屉',17452:'四箱梨、李、瓜；门口两层斜摊，梨在最前'}
H=[]
for w in(17655,17654,17653,17652,17651,17657,17656,17448,17449,17450,17451,17452):
    p=T[w]['位置'];f=F[str(w)];j=json.load(open(f'out/f{w}.json'));dj=json.load(open(f'out/door{w}.json'));lm=json.load(open(f'out/lamp{w}.json'))
    H.append({'编号':w,'用途':T[w]['用途'],'先看见':FIRST[w],'门面正中':p['门面正中'],'往右':p['往右'],'往屋里':p['往屋里'],'地板海拔':f['floor'],'旧设计的地板':p['一楼地板海拔'],'门前人行道比地板低':round(-f['door'],3),'门前石阶级数':(int(np.ceil(-f['door']/.175))-1 if -f['door']>.24 else 0),'颜色':S[str(w)],'门面做法':{k:S[str(w)].get(k) for k in('面','窗式','框','没棚','雨披') if S[str(w)].get(k)},'门':{'门轴':[dj['x'],0,-dj['深']],'宽':dj['宽'],'高':dj['高'],'推开往哪边转':dj['朝'],'营业时开几度':dj['开']},'吊灯':[[round(q[0],3),round(q[2],3),round(-q[1],3)] for q in lm[:4]],'楼上的窗':[dict(x=q['中'],y=round(q['底'],3),花箱=q['花箱']) for q in j['win']]})
P=[{'名':s['k'],'原点':s['O'],'往右':s['R'],'往屋里':s['I'],'从':s['a'],'到':s['b'],'到路边':s['kerb']} for s in sd]
K=[]
for i,t in enumerate(tr['new']):K.append({'x':round(t[0],3),'z':round(t[1],3),'y':None if t[3] is None else round(t[3],3),'模型':i%3,'转':round(i*2.1%6.283,3),'大小':round(.94+(i*.37)%.13,3)})
json.dump({'房子':H,'人行道':P,'新的街树':K,'拿掉的旧树':[[round(q[0],2),round(q[1],2)] for q in tr['old']]},open('/tmp/pk/station/street.json','w'),ensure_ascii=False,indent=1);print(len(H),len(K),len(tr['old']))

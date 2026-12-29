"""Reconcile the full trace report to the authored notes in their original order.

Run after check_traces.py --report. This command only writes review CSVs, never
changes a room or upgrades the status of any note. Narrative triage is a hint
for a human reviewer; structural facts are read from the actual layout.
"""
from argparse import ArgumentParser
from collections import Counter, defaultdict
import csv
from pathlib import Path
import json

import traces

DOC=Path(__file__).resolve().parents[2]/'docs/design/godot3d/homes/wheat'
NO_STAIR='缺楼梯或楼梯定位'
NO_RUG='缺可定位的地垫'
NO_ROOM='缺独立房间'
UNCLEAR='先核对指代或参照物'
HARD='现有结构或家具需要改型'
REVIEW='可见性或摆放需复核'
ACTION='人物动作或剧情'
SOUND='声音或气味'
TIME='光照、天气或时间'
CONCEALED='藏在内部或随身'
WAIT='需核对支撑和净空'


def flag(h,s,state):
    floors=h['里面']
    rooms=[r for floor in floors for r in floor.get('房间',[])]
    def has(*tokens):return any(t in s for t in tokens)
    if has('楼梯') and not (h.get('楼梯') or any(f.get('上楼') for f in floors)):
        return NO_STAIR
    if state=='待定位':
        if has('毯子边','圆毯','地垫边') and not any(r.get('地毯') for r in rooms):
            return NO_RUG
        if has('浴室门口') and not any(r.get('类')=='bath' or any(t in r.get('名','') for t in ('洗澡','浴室')) for r in rooms):
            return NO_ROOM
        if has('卡着一只','第一只飞丢'):
            return UNCLEAR
        return WAIT
    if has('藏在','看不见','口袋','抽屉里','枕头里','冰箱里','后面藏','下面埋','塞进','腹里面'):
        return CONCEALED
    if has('味道','响','闻到','香味','闻不','没有声音','听得见','听到','声音','刹车声','香气','说话声','薄荷味','会唱歌','滴答','吱呀'):
        return SOUND
    if has('开灯','上楼的灯','会亮','白天拉着','灯不关','会发光','会动','下雨时','会开花','起风时','会摇','会转动','越亮','随风','下雨的时候'):
        return TIME
    if has('门把手','椅背','抽屉','椅子','凳子','窗户朝','窗只开','桌脚','墙刷','墙角的纸','地板','桌面','桌子','靠背','楼梯','屋顶','工具墙','木板','门扇','门轴','灶台','开了一条窗','晾衣竿','晒衣竿','冰箱','桌角','吧台','靠窗的','柜台','桌底'):
        return HARD
    if has('翅膀都要','留给','瘦','每天都要','卖得','邻居','拿去','不卖','自己吃','睡前','给自己喝','摸过','袖口','掌心','握手','手指','模仿','说话','飞上去','不会走','不敢','都会','客人来','每次都','叫吃饭','睡着','才知道','从来不','一家人','睡在','孩子们','开口','没见过','先问','经常','跟着走','订了','吃饭','生日','每个人','认得','说完','只有自己','客人说','没人知道','帮忙','不愿意','没有来过','从来没','记得','舍不得','不记得','没有人来','早上第一','习惯了','收摊','把手放','坐着看'):
        return ACTION
    return REVIEW


def report(root,full):
    areas=traces.PLACES|dict(star='星川')
    details=defaultdict(list)
    with full.open(encoding='utf-8-sig',newline='') as f:
        for area,uid,note,state in list(csv.reader(f))[1:]:
            details[area,uid].append((note,state))
    cases=[]
    count=Counter()
    seen=set()
    for slug,area in areas.items():
        plans=json.loads((traces.OUT/(slug+'.json')).read_bytes())
        for h in traces.plans_for(root,slug):
            if not h.get('里面') or not h.get('痕迹'):continue
            uid=str(h['编号'])
            notes=details[area,uid]
            assert h['痕迹']==[s for s,_ in notes],(area,uid)
            assert (area,uid) not in seen
            seen.add((area,uid))
            applied=sum(state=='已放置局部细节' for _,state in notes)
            assert applied<=len(plans.get(uid,[])),(area,uid)
            for s,state in notes:
                if state=='已放置局部细节':continue
                reason=flag(h,s,state)
                cases.append((area,uid,s,state,reason))
                count[reason,state]+=1
    assert set(details)==seen
    with (DOC/'pending.csv').open('w',encoding='utf-8-sig',newline='') as f:
        out=csv.writer(f,lineterminator='\n')
        out.writerow(['地区','房号','设计说明','状态','复核方向（建议）'])
        out.writerows(cases)
    print(len(cases),count)


if __name__=='__main__':
    p=ArgumentParser()
    p.add_argument('map',type=Path)
    p.add_argument('report',type=Path)
    args=p.parse_args()
    report(args.map,args.report)

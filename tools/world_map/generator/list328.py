# 麦丘: wheat at the foot of the windmill and between the houses of 风车弯 (user, 2026-12-28 02:09)
import json,sys;sys.path.insert(0,'/tmp/h');import newplan
_D8=json.load(open('/tmp/h/plan_麦丘.json'))
for _a in _D8['加地']: _a.update({'作物':'小麦','角度':-.627 if '风车脚下' in _a['名字'] else -2.846,'说明':'种到风车脚下的麦子，小路从中间穿过去。' if '风车脚下' in _a['名字'] else '房子中间的麦田，一直种到院墙外面。'});_a.pop('名字')
newplan.small(_D8,W)

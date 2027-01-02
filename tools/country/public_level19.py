"""Check the surveyed level against each shell, without touching its elevation."""
import csv
import numpy as np
import shapely as sh
import large_plan as lp

HEADERS=['初判','图纸首层','实装首层','高差','主体范围差','各层最低屋面净空','旧城标高试验']
def targets(root,baseline):
    labels={}
    with (root/'public/sites.csv').open(encoding='utf-8-sig') as f:
        for r in csv.DictReader(f):
            if r['通行层'] in ('屋顶低于顶层净高','首层高程不符'):
                labels[r['地区'],r['编号']]=r['通行层']
    rows=[dict(r,初判=labels[r['地区'],r['编号']]) for r in baseline if (r['地区'],r['编号']) in labels]
    assert len(rows)==38
    return rows


def review(row,d,e,mesh,local,trial):
    key=row['编号']
    p=d['位置']
    level=p['一楼地板海拔']
    row.update(图纸首层=level,实装首层=e[1],高差=round(e[1]-level,3))
    skin='Stone' if row['地区']=='oldcity' else 'Walls'
    wall=local(mesh[skin])
    wall=wall[(wall[:,:,2].min(1)<1.5)&(wall[:,:,2].max(1)>1.95)&(np.ptp(wall[:,:,2],axis=1)>1.8)]
    base=sh.union_all([lp.footprint(v) for v in d['体量']])
    bounds=np.r_[wall[:,:,:2].min((0,1)),wall[:,:,:2].max((0,1))]
    delta=float(np.max(np.abs(bounds-base.bounds)))
    row['主体范围差']=round(delta,3)
    # Check load-bearing walls, not overhanging trim, against actual door reveals.
    reveal=min(q['墙厚'] for q in d['里面'][0]['门'] if q.get('大门'))/2
    if delta>reveal:return '主体墙面偏离超过门框半厚'
    if key=='2257':
        return '2257校舍79.007与2258楼梯间79.100不同标高，四层屋顶操场需共用梯口，设计首层78.7'
    roof=next((local(mesh[m]) for m in ('Roofs','Roof','Copper') if m in mesh),None)
    assert roof is not None
    clear=[]
    for f in d['里面']:
        # Are any *interior* points of this floor under a low roof? A low
        # detached porch outside the walls is not part of the upper floor.
        ids={b['体量'] for band in f['墙']for b in band['块']}|set(f.get('没有墙的体量',[]))
        zone=sh.union_all([lp.footprint(d['体量'][i-1]) for i in ids]).buffer(-.08)
        tris=roof[sh.intersects(sh.polygons(roof[:,:,:2]),zone)]
        assert len(tris)
        clear.append(float(tris[:,:,2].min()-f['地板高']))
    row['各层最低屋面净空']=' / '.join(f'{z:.3f}' for z in clear)
    if key=='2400':return '钟塔墙顶6.2低于三层6.4，螺旋梯从首层直接上三层，主楼梯另接二层'
    if key=='2315':return '三层地板8.5，实装9.2有整圆石板，净空仅0.7，设计锥顶从12.4起'
    if min(clear)<2:return '实装屋面侵入房间净空'
    if key=='2275':
        return '与2273花见超市主体相交约12.02平方米，涉及卖场和店长室，首层高差0.614m，需分开建筑'
    if key=='3487':
        return '仓库与9292铁锚巷27号右后角主体相交约0.342平方米，且标高有差'
    if row['地区']=='oldcity':
        assert d['名字'].startswith('码头仓库') and len(d['地图编号'])==1
        if not trial:return '旧城排除在标高自动同步以外，需确认一楼标高'
        row['旧城标高试验']='仅副本'
    # Relative coordinates of every floor remain untouched. Use one origin
    # for the door and all floor slabs, with no additional terrain offset.
    p['一楼地板海拔']=e[1]

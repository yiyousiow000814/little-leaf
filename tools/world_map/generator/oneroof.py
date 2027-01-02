# oneroof.py : neighbours under one roof (合成一栋 of 旧城区) have one eave and one ridge; the floors step with the street, the wall below takes up the difference
import json
def oneroof(rows,plan='plan_旧城区_大小高低.json'):
    o=[]
    for h in json.load(open(plan))['合成一栋']:
        I=[int(i) for i in h['旧编号']];g=h['大块'];ea=round(max(rows[i][1] for i in I)+3.2+3*(h['层数']-1),1);ri=round(ea+min(9,min(g['w'],g['d'])*.35),1)
        for i in I: z=rows[i][1];rows[i][3:6]=[round(ea-z,1),round(ri-z,1),ri]
        o.append({'房子':I,'大块':g,'层数':h['层数'],'屋檐海拔':ea,'屋脊海拔':ri})
    return o
if __name__=='__main__':
    f='gamedata/房子高度.json';D=json.load(open(f));assert all(i==r[0] for i,r in enumerate(D['房子']));oneroof(D['房子']);json.dump(D,open(f,'w'),ensure_ascii=False,separators=(',',':'))

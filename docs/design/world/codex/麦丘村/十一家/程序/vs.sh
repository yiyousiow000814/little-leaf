# vs.sh HID "名,u,v,y,u2,v2,y2,hour,fov;…" "zm u,v,y"   在村子里拍（y 是海拔）
cd /tmp/w; python3 - "$@" <<'P'
import json,sys,math
sys.argv=sys.argv[1:]
H,S=sys.argv[0],sys.argv[1];Z=sys.argv[2] if len(sys.argv)>2 else ''
b=[q for q in json.load(open('/tmp/mq/麦丘村.json')) if str(q['编号'])==H][0];q=b['位置'];o=q['门面正中'];r=q['往右'];i=q['往屋里'];g=lambda u,v:(o[0]+r[0]*u+i[0]*v,o[1]+r[1]*u+i[1]*v)
L=[]
for s in S.split(';'):
    n,*v=s.split(',');v=list(map(float,v));a=g(*v[:2]);c=g(*v[3:5]);L.append(dict(name=f'{H}_{n}',eye=[a[0],v[2],a[1]],at=[c[0],v[5],c[1]],abs=True,hour=v[6],fov=v[7],w=1400,h=875))
json.dump(L,open('/tmp/n/vs.json','w'));hw=b['宽']/2;u0=min([-hw]+[k['范围'][0] for k in b['旁边的块']])-.7;u1=max([hw]+[k['范围'][2] for k in b['旁边的块']])+.7
json.dump([g(u0,-1.25),g(u1,-1.25),g(u1,b['深']+.7),g(u0,b['深']+.7)],open(f'/tmp/gt/maiqiu_houses/foot_{H}.json','w'))
B=[(-hw,0,hw,b['深'])]+[tuple(k['范围']) for k in b['旁边的块']];json.dump([[g(a,c),g(d,c),g(d,e),g(a,e)] for a,c,d,e in B],open(f'/tmp/gt/maiqiu_houses/blocks_{H}.json','w'))
if Z:
    u,v,y,tu,tv=map(float,Z.split(','));p=g(u,v);t=g(tu,tv);print(f'{p[0]},{y},{p[1]},{math.degrees(math.atan2(t[0]-p[0],t[1]-p[1]))}',file=open('/tmp/n/zm.txt','w'))
else:open('/tmp/n/zm.txt','w').write('')
P
rm -rf /tmp/n/g9/maiqiu_houses; cp -r /tmp/gt/maiqiu_houses /tmp/n/g9/; cp /tmp/gt/.godot/imported/* /tmp/n/g9/.godot/imported/
cd /tmp/n; HIDS=$1 ZM=$(cat zm.txt) bash run9c.sh maiqiu vs.json outv mqnew > lvs.txt 2>&1; grep -iE "script error|parse error|HIDE|CUT|CLIP" -A1 lvs.txt | head -${N:-12}

"""拍照用的四周：原来的地（挖掉高速让位的地方）、水面、旧路、树、大桥的主塔吊索。python3 ctx.py 名字:沿线 …；出到 gd/环境/线/"""
import sys
from core import *
import line as Lx, clash, subprocess, csv, io
GD='工作目录/高速/gd/环境/线/';WT=np.array(lay.Image.open(W+'wd/水面高度图_16位.png')).astype(float)/50-200
CELL=json.load(open(W+'map/docs/design/world/codex/城外/格子.json'))
def holes():
    J=json.load(open(HERE+'全线/让位.json'));P=lambda r:sh.make_valid(sh.Polygon(r[0],[q for q in r[1:] if len(q)>3]));o=[P(q) for q in J['出入口']]+[sh.Polygon(q['范围']) for q in J['桥台前']]+[sh.Polygon(q) for q in J['路面']]
    for q in J['坡']:          # 只照让位.json 挖，跟以后游戏里挖的一样
        a=np.array(q['外边']);s=np.linspace(q['从'],q['到'],len(a)) if 's' not in q else np.array(q['s']);o+=[sh.Polygon(np.r_[a[i:i+2],xy(s[i:i+2],0.)[::-1]]) for i in range(len(a)-1)]
    for k in cfg.T:          # 隧道自己换掉的地
        f=f'工作目录/高速/out/{k}/尺寸和位置.json'
        if k!='零件':o+=[sh.Polygon(r) for r in json.load(open(f))['地形']['圈']]
    return sh.union_all([sh.make_valid(q) for q in o],grid_size=.01)
def water(x,y):
    i=np.clip((np.asarray(y)/6).astype(int),0,WT.shape[0]-1);j=np.clip((np.asarray(x)/6).astype(int),0,WT.shape[1]-1);return WT[i,j]
def trees(x0,y0,x1,y1):
    o=[];cells=CELL.get('格子',CELL) if isinstance(CELL,dict) else CELL
    for q in TREEF:
        try:t=subprocess.run(['git','-C','工作目录/little-leaf','show','FETCH_HEAD:'+q],capture_output=True,timeout=40).stdout.decode('utf-8-sig')
        except Exception:continue
        for r in csv.DictReader(io.StringIO(t)):
            x,y=float(r['x']),float(r['y'])
            if x0<x<x1 and y0<y<y1:o.append((x,y,float(r.get('树冠半径') or r.get('树冠') or 4)))
    return o
TREEF=[]
if __name__=='__main__':
    import geom
    HO=holes()
    for a in sys.argv[1:]:geom.place(a,HO)

# python3 pkg.py id 站名 "程序1 程序2"  ：把成品、图、图纸、色号、程序收成一包 -> /tmp/t/pk_id，再放进干净项目试导入
import sys,os,shutil,glob,subprocess,re
I,N,PR=sys.argv[1:4];O=f'/tmp/t/pk_{I}';shutil.rmtree(O,ignore_errors=True);J=os.path.join
T=J(O,'Godot/terrain/stations');shutil.copytree(f'terrain/stations/{I}',J(T,I))
for f in glob.glob('terrain/stations/*.gd*'):
    if not f.endswith(('.uid','.import')) and 'photo' not in f and not(I!='oasis' and 0):shutil.copy(f,T)
os.makedirs(J(O,'Godot/look'));[shutil.copy('look/'+q,J(O,'Godot/look')) for q in('颜色.gdshaderinc','anime_color.gdshaderinc')]
os.makedirs(J(O,'图/游戏里'))
for f in glob.glob('拍/看_*.jpg'):shutil.copy(f,J(O,'图/游戏里',os.path.basename(f)[2:].replace('图_','').replace('新_','').replace('夜_','晚上_').replace('近_','近看_')))
for f in glob.glob(f'设计图_{I}/*.jpg'):shutil.copy(f,J(O,'图'))
shutil.copytree(f'图纸_{I}',J(O,'图纸'));shutil.copy(f'色号_{I}.csv',J(O,'色号.csv'))
for q in('门窗表','家具和灯'):
    if os.path.exists(f'{q}_{I}.csv'):shutil.copy(f'{q}_{I}.csv',J(O,q+'.csv'))
import sys as _s;_s.path.insert(0,'/tmp/t');import collect
def put(fs,d):
    os.makedirs(d,exist_ok=True)
    for f in fs:
        x=open(f).read().replace('story/','story/').replace('/tmp/x2/w/','game/');open(J(d,os.path.basename(f)),'w').write(x)
M1,D1=collect.scan(['/tmp/t/'+f for f in PR.split()]);M2,D2=collect.scan(['/tmp/t/c_%s.py'%N,'/tmp/t/town_s.py','/tmp/t/pt.sh'])
put(M1,J(O,'程序/造模型'));put([f for f in M2 if f not in M1],J(O,'程序/设计图'))
g=[f for f in glob.glob('*.py')+glob.glob('*.gd')+glob.glob('*.sh')+glob.glob(f'*_{I}.json') if f not in('pkg.py','cal.gd','fv.gd') and (not re.search(r'_(leaf|forest|sea|old|sakura|bridge)\.py',f) or f.endswith(f'_{I}.py'))];put(['/tmp/t/gds/'+f for f in g]+['/tmp/t/gdp/colors.py','/tmp/t/collect.py'],J(O,'程序/Godot和图纸'))
if os.path.exists(f'重做_{I}.md'):shutil.copy(f'重做_{I}.md',J(O,'程序/怎么重新做.md'))
DATA=sorted(set(f for f in D1+D2 if os.path.getsize(f)<3e7));print('数据',DATA);open('/tmp/t/data_%s.txt'%I,'w').write('\n'.join(DATA))
if os.path.exists(f'说明_{I}.md'):shutil.copy(f'说明_{I}.md',J(O,'说明.md'))
C='/tmp/t/clean';shutil.rmtree(C,ignore_errors=True);shutil.copytree(J(O,'Godot'),C);shutil.copytree('town',J(C,'town'));shutil.copy('project.godot',C)
G='/opt/gd/Godot_v4.6.3-stable_linux.x86_64'
open(J(C,'t.gd'),'w').write(f'''extends SceneTree
func _init():
	var s = load("res://terrain/stations/{I}/station.tscn").instantiate()
	get_root().add_child.call_deferred(s)
	for i in 20:await process_frame
	s.set_hour(21.)
	s.set_hour(14.)
	print("节点 ", s.find_children("*", "", true, false).size(), " 碰撞 ", s.find_children("*", "CollisionShape3D", true, false).size(), " 电梯 ", s.find_children("电梯_*", "", false, false).size())
	quit()
''')
for a in(['--import'],['-s','t.gd']):
    r=subprocess.run([G,'--headless','--path',C]+a,capture_output=True,text=True,timeout=110);x=r.stdout+r.stderr;print('\n'.join(l for l in x.split('\n') if re.search('ERROR|节点',l) and 'leaked' not in l)[:1500])

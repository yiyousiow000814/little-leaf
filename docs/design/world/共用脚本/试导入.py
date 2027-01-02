# 成品夹拷进一个干净的 Godot 项目，导入、放出来、数一数：
#   python3 试导入.py godot程序 场景的res路径 夹或文件 [夹或文件…]
# 每个夹里面的东西拷到项目根（例如 某车站/Godot）；夹后面写 =名 就拷成那个名字（例如 路灯夹=town）；project.godot 也当文件给
# 只印：错几处（前五条）、节点、碰撞、网格各几个。全部输出写在当前夹的 试导入.txt
import sys,os,re,shutil,subprocess,tempfile
G,sc=sys.argv[1:3];C=tempfile.mkdtemp()
for a in sys.argv[3:]:
    p,_,n=a.partition('=')
    if os.path.isdir(p):shutil.copytree(p,os.path.join(C,n) if n else C,dirs_exist_ok=True,ignore=shutil.ignore_patterns('.godot'))
    else:shutil.copy(p,os.path.join(C,n or os.path.basename(p)))
open(C+'/_t.gd','w').write('''extends SceneTree
func _init():
	_go.call_deferred()
func _go():
	var s = load("%s").instantiate()
	get_root().add_child(s)
	for i in 20:await process_frame
	var n := [s.find_children("*", "", true, false).size()]
	for c in ["CollisionShape3D", "MeshInstance3D", "MultiMeshInstance3D"]:n.append(s.find_children("*", c, true, false).size())
	print("数到 节点 %%d 碰撞 %%d 网格 %%d 多网格 %%d" %% n)
	quit()
'''%sc)
o=''
for a in(['--import'],['-s','_t.gd']):
    r=subprocess.run([G,'--headless','--path',C]+a,capture_output=True,text=True,timeout=600);o+=r.stdout+r.stderr
open('试导入.txt','w').write(o);shutil.rmtree(C)
E=[l for l in o.split('\n') if re.search('ERROR|Parse Error',l) and 'leaked' not in l and 'still in use' not in l]
print(f'错 {len(E)}',*E[:5],sep='\n');print(*(re.findall('数到.*',o) or ['没放出来，看 试导入.txt']))

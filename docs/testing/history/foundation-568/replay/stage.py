from pathlib import Path
import shutil,os,subprocess,sys,json
q=Path(__file__).resolve().parent
b=q
def write(p,s):p.write_bytes(s.encode())
source=b/'native'
ranges={'roles':[(7213,7276)],'valid1':[(9687,9750)],'valid2':[(7282,7345)],'valid3':[(7314,7377)],'counter':[(3694,3787),(6484,6577)]}
def stage(kind):
 proj=q/({'lift':'chef','lower':'follow'}.get(kind,kind))
 if not proj.exists():shutil.copytree(source,proj)
 for job,intervals in ranges.items():
  s=(b/'project'/f'{job}.gd').read_text()
  s=s[:s.index('func encode_asset')]+s[s.index('func run():'):]
  condition=' or '.join(f'(tick>={lo} and tick<={hi})' for lo,hi in intervals)
  s=s.replace(' start_trace("roles.jsonl")',' var idx=FileAccess.open(home+"/index.jsonl",FileAccess.WRITE)').replace(' finish_trace()',' idx.close()')
  s=s.replace('  sample_roles(game)',f'''  if {condition}:
   var i={0 if job=='counter' else 1}
   var a=game.illustration
   var actor=game.staff_states[i]
   var center=a._render_position("staff_"+str(i),actor.pos)
   var p=a.iso(center.x,center.y)
   a.queue_redraw()
   await RenderingServer.frame_post_draw
   var shot=root.get_texture().get_image()
   var rect=Rect2(Vector2i(p)-Vector2i(130,140),Vector2i(260,230))
   check(shot.get_region(rect).save_png(home+"/"+str(tick)+".png")==OK,"image")
   idx.store_line(JSON.stringify([tick,actor.art_action,actor.art_phase,p.x,p.y,a.ui_scale*a.zoom,shot.get_size()]))
  if tick>={intervals[-1][1]} and i_am_short:break'''.replace('i_am_short','true' if job!='counter' else 'false'))
  s=s.replace(" menu_fixture(game,payments)"," menu_fixture(game,payments)\n while game.cafe_intro.preparing:await process_frame\n game.cafe_intro.finish()\n game.ui.hide()\n for frame in 4:await process_frame\n game.paused=false\n seed(540)") 
  s=s.replace(" await release_game(game)"," await release_game(game)\n for frame in 4:await process_frame")
  write(proj/f'{job}.gd',s)
 if kind=='lower':exec((q/'base_grip.py').read_text(),dict(proj=proj,source=source,write=write,q=q))
 if kind=='lift':exec((q/'service_chef.py').read_text(),dict(proj=proj,source=source,write=write,q=q))
 if kind=='chef':exec((q/'chef_trial.py').read_text(),dict(proj=proj,source=source,write=write,q=q))
 if kind in ('trial','follow'):exec((q/('trial.py' if kind=='trial' else 'continuity.py')).read_text(),dict(proj=proj,source=source,write=write,q=q))
 return proj
def run(kind,job,version):
 proj=stage(kind)
 dest=q/'saveguard'/version/(kind+job)
 dest.mkdir(parents=True)
 home=dest.as_posix()
 env=dict(os.environ,**{k:home for k in ('APPDATA','LOCALAPPDATA','HOME','XDG_DATA_HOME','XDG_CONFIG_HOME','XDG_CACHE_HOME','PERF_OUTPUT','MANUAL_CAPTURE_OUTPUT')},GODOT_SILENCE_ROOT_WARNING='1')
 with (dest/'engine.log').open('wb') as f:
  r=subprocess.run([env['GODOT_BIN'],'--path',str(proj),'--audio-driver','Dummy','--resolution','1360x880','--position','10,10','--disable-vsync','--verbose','--script','res://'+job+'.gd','--','--fresh-review'],env=env,timeout=42,stdout=f,stderr=f)
 log=(dest/'engine.log').read_text(errors='replace')
 print(kind,job,r.returncode,log[-380:],flush=True)
 if r.returncode or 'SCRIPT ERROR' in log or 'ERROR:' in log:raise RuntimeError(log[:500])
 a=(dest/'timeline.jsonl').read_bytes()
 c=(b/'saveguard'/job/'timeline.jsonl').read_bytes()
 print(len(a),len(c),'baseline',c.startswith(a),flush=True)
if __name__=='__main__':
 if sys.argv[1]=='stage':stage('original');stage('trial')
 else:
  for job in sys.argv[3:] or ranges:
   for kind in sys.argv[2].split(','):run(kind,job,sys.argv[1])

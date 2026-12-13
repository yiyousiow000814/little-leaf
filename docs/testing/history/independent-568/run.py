import sys,os,shutil,hashlib,json,subprocess as sp,time,statistics as st
from pathlib import Path
D=Path(__file__).resolve().parent
R=Path(os.environ['LEAF_REPO'])
sys.path.insert(0,str(R/'tools/build'))
from project_layout import stage_project
V=Path(os.environ['LEAF_STAGE'])
P=D/'bench'
QA=D/'qa'
engine=Path(os.environ['GODOT_BIN'])
files=['scripts/gameplay/cafe_manual_cleanup.gd','scripts/gameplay/cafe_checkout.gd']
def orig(f):return sp.check_output(['git','show','a7e3fc28:game/'+f],cwd=R)
def sha(b):return hashlib.sha256(b).hexdigest()
def prepare():
 if not P.exists():shutil.copytree(V,P,ignore=shutil.ignore_patterns('*.bin'))
 if not QA.exists():stage_project(R,QA,tests=True)
 for f in [*files,'tests/service/test_manual_ground_cleanup.gd','tests/service/test_work_claim_policy.gd']:
  shutil.copyfile(R/f if f.startswith('tests/') else R/'game'/f,QA/f)
 for f in files:
  (D/('A-'+Path(f).name)).write_bytes(orig(f))
  (D/('B-'+Path(f).name)).write_bytes((R/'game'/f).read_bytes())
 # Identical lightweight spans. Sample gameplay only. Don't call save or capture during timing.
 main=(V/'scripts/main.gd').read_text()
 assert main==orig('scripts/main.gd').decode()
 main=main.replace('func _process(delta):','var spans=[0,0,0,0]\nfunc _process(delta):\n\tvar sample_start=Time.get_ticks_usec()\n\tvar hook_start=sample_start\n\tspans=[0,0,0,0]')
 def timed(s,first,last,i,n):
  tab='\t'*n
  assert s.count(first)==1 and s.count(last)==1,(first,last)
  a=s.index(first);b=s.index(last,a)+len(last)
  return s[:a]+'hook_start=Time.get_ticks_usec()\n'+tab+s[a:b]+'\n'+tab+f'spans[{i}]=Time.get_ticks_usec()-hook_start'+s[b:]
 main=timed(main,'if interaction!=null: interaction.refresh(get_viewport().get_mouse_position())','if compact_ui!=null:compact_ui.update_pointer()',0,2)
 main=timed(main,'_tick_live_service(world_delta)','_animate_staff(world_delta,true)',1,2)
 main=timed(main,'visual_timer=0; _update_ui()','visual_timer=0; _update_ui()',2,2)
 main=main.replace('\t_music_tick(delta)\n\nfunc _update_people','\t_music_tick(delta)\n\tspans[3]=Time.get_ticks_usec()-sample_start\n\nfunc _update_people')
 assert 'spans[3]' in main
 (P/'scripts/main.gd').write_text(main,newline='\n')
 perf=(V/'perf_web.gd').read_text()
 perf=perf.replace(' var phase_samples=', ' var phase_samples=')
 perf=perf.replace(' var data=[]\n var alloc',' var cpu_rows=[]\n var data=[]\n var alloc').replace('  phase_samples.append','  cpu_rows.append(game.spans)\n  phase_samples.append').replace(' report["data"]=data',' report["data"]=data\n report["cpu"]=cpu_rows\n report["end_state"]=JSON.stringify([game.model.coins,game.model.customers,game._current_service_snapshot()], "",true,true).sha256_text()')
 assert 'var cpu_rows' in perf
 (P/'perf_web.gd').write_text(perf,newline='\n')
 install('B')
def install(arm):
 for f in files:shutil.copyfile(D/(arm+'-'+Path(f).name),P/f)
 digest=hashlib.sha256()
 for f in sorted(P.rglob('*')):
  if f.is_file() and '.godot' not in f.parts and f.name!='candidate.sha':
   digest.update(f.relative_to(P).as_posix().encode()+b'\0'+hashlib.sha256(f.read_bytes()).digest())
 (P/'candidate.sha').write_text(digest.hexdigest())
def run(name,proj,flags,scenario=''):
 t=time.monotonic()
 dest=D/name
 profile=dest/'saveguard'
 profile.mkdir(exist_ok=False,parents=True)
 env=dict(os.environ,HOME=str(profile),APPDATA=str(profile),LOCALAPPDATA=str(profile),XDG_DATA_HOME=str(profile),PERF_SCENE=scenario,PERF_OUTPUT=str(dest))
 print(name,time.strftime('%H:%M:%S'),flush=True)
 with (dest/'native.log').open('wb') as out:
  res=sp.run([str(engine),'--path',str(proj),*flags],env=env,stdout=out,stderr=sp.STDOUT,timeout=70)
 log=(dest/'native.log').read_text(errors='replace')
 print(round(time.monotonic()-t,2),res.returncode,flush=True)
 if res.returncode or 'ERROR:' in log:
  print(log[-1100:],flush=True)
  raise RuntimeError(name)
 if not scenario:return
 x=json.loads((dest/'result.json').read_bytes())
 assert not x['errors'] and x['end_ticks']==198 and not x['supervision']['hidden']
 assert all(x[k]['visible'] and x[k]['focused'] and not x[k]['save_calls'] for k in ('before','after'))
 assert x['supervision']['source']==(proj/'candidate.sha').read_text()
 assert len(x.get('full',[]))==(150 if scenario.startswith('watch_') else 0)
 print(x['end_state'][:9],x['camera_digest'][0],*[round(st.mean(col)/1000,3) for col in zip(*x['cpu'])],sorted(a[0] for a in x['data'])[142]/1000,flush=True)
def test(t):
 loc='building' if t=='floor_claim_retry' else 'world' if t=='street_service_save' else 'service'
 native=t=='manual_ground_cleanup'
 run('final-'+t,QA,(['--resolution','1360x880','--disable-vsync'] if native else ['--headless'])+['--audio-driver','Dummy','--script','res://tests/'+loc+'/test_'+t+'.gd'])
def bench(arg):
 arm=arg[0]
 install(arm)
 scene=('watch_' if 'watch' in arg else '')+'pan_'+('WLM' if 'ordinary' in arg else 'WM')
 run(arg,P,['--resolution','1360x880','--audio-driver','Dummy','--disable-vsync','--fixed-fps','60'],scene)
if __name__=='__main__':
 if (D/'SHA256SUMS').exists():raise SystemExit('Copy run.py alone to a fresh scratch directory')
 for arg in sys.argv[1:]:
  if arg=='prepare':prepare()
  elif arg=='import':run('import',QA,['--headless','--import'])
  elif arg=='benchimport':run('benchimport',P,['--headless','--import'])
  elif arg.startswith(('A-','B-')):bench(arg)
  else:test(arg)

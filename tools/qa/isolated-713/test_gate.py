import copy,gate as g
A='1'*40;B='2'*40;grant=dict(purpose='provider-preflight-only-713-v1',a=A,wid=46,issued=10,expires=70)
run=dict(workflow_id=46,path=g.W,id=777,run_number=1,run_attempt=1,head_sha=B,repository=g.R,event='push',head_branch='main')
event=dict(repository=g.R,type='push',ref='refs/heads/main',protected=True,created=False,deleted=False,forced=False,run_id=777,attempt=1,before=A,after=B,parents=[A])
def reject(fn):
 try: fn()
 except (ValueError,KeyError):return
 raise AssertionError('negative accepted')
assert g.slot(grant,run,event,20)=='ELIGIBLE_EDGE_ONLY'
n=0
for obj,k,v in [('r','workflow_id',47),('r','run_number',2),('r','run_attempt',2),('r','id',778),('r','repository','fork'),('r','event','workflow_dispatch'),('r','path','other'),('e','before','3'*40),('e','forced',True),('e','protected',False),('e','parents',[B]),('e','ref','refs/heads/pr'),('g','expires',20)]:
 args=[grant.copy(),run.copy(),event.copy(),20];args[{'g':0,'r':1,'e':2}[obj]][k]=v;reject(lambda:g.slot(*args));n+=1
def tree(key,els): return {'sha':key,'truncated':False,'tree':[{'path':p,'mode':m,'type':t,'sha':s} for p,m,t,s in els]}
def d(p,s):return (p,'040000','tree',s)
def b(p,s):return(p,'100644','blob',s)
t={'o':tree('o',[b('game','g')]),'n':tree('n',[b('game','g'),d('.qualification','q')]),'q':tree('q',[d('stock-713','s')]),'s':tree('s',[b('provider-preflight.once','m')])};blob={'m':g.BYTES}
assert g.marker_delta('o','n',t,blob)=='EXACT_MARKER_ONLY'
for k,entries in [('n',[b('game','changed'),d('.qualification','q')]),('q',[d('stock-713','s'),b('extra','z')]),('s',[('provider-preflight.once','120000','blob','m')]),('s',[b('provider-preflight.once','m'),b('provider-preflight.once','m')])]:
 nt=dict(t);nt[k]=tree(k,entries);reject(lambda:g.marker_delta('o','n',nt,blob));n+=1
nt=dict(t);nt['q']={**t['q'],'truncated':True};reject(lambda:g.marker_delta('o','n',nt,blob));reject(lambda:g.marker_delta('o','n',t,{'m':b'other'}));n+=2
print(f"2 positive edge-only fixtures; {n} negative fixtures; no admission, process, API or browser.")

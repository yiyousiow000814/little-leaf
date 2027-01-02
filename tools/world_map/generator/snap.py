# keeps a paused copy of the build at a few points, so a change further on does not need the whole build again. SNAP=1 python3 build.py ; then: echo > go_<point>
import os,sys,signal,time as _tm
def _snap(pt,G,F_='build2.py'):
    if not os.environ.get('SNAP'): return
    pf=f'/tmp/h/snap_{pt}.pid'
    try: os.kill(int(open(pf).read()),9)
    except Exception: pass
    sys.stdout.flush();pid=os.fork()
    if pid==0: return                                    # the child goes on building
    open(pf,'w').write(str(os.getpid()));signal.signal(signal.SIGCHLD,signal.SIG_IGN);go=f'/tmp/h/go_{pt}'
    while 1:
        _tm.sleep(.3)
        if not os.path.exists(go): continue
        try: os.remove(go)
        except OSError: continue
        if os.fork()==0:
            f=open('/tmp/h/b.log','w');os.dup2(f.fileno(),1);os.dup2(f.fileno(),2);G['t0']=_tm.time();s=open('/tmp/h/'+F_).read();m=f"_snap('{pt}',globals()"+(")\n" if F_=='build2.py' else f",'{F_}')\n");rc=0
            try: exec(compile(s[s.index(m)+len(m):],'build2',"exec"),G)
            except BaseException: import traceback;traceback.print_exc();rc=1
            sys.stdout.flush()
            if not rc: 0
            os.system('echo END >> /tmp/h/b.log');os._exit(0)

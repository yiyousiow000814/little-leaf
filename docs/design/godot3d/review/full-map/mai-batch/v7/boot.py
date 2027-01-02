import subprocess as sp, time, os, sys, json, re
from pathlib import Path
import ctypes as ct
class Memory(ct.Structure):
    _fields_=[("size",ct.c_ulong),("faults",ct.c_ulong)]+[(name,ct.c_size_t) for name in ("peak","rss","q1","q2","q3","q4","page","peak_page")]
getmem=ct.WinDLL("psapi",use_last_error=True).GetProcessMemoryInfo
getmem.argtypes=[ct.c_void_p,ct.POINTER(Memory),ct.c_ulong]
getmem.restype=ct.c_int

exe,root=sys.argv[1:3]
root=Path(root).absolute()
root.mkdir(exist_ok=False)
script=Path(__file__).resolve().with_name("boot.gd")
env=dict(os.environ)
for key in ('APPDATA','LOCALAPPDATA'):
    env[key]=str(root/key)
    (root/key).mkdir()
for run in ['first','repeat']:
    d=root/run
    d.mkdir()
    trace=[]
    cmd=[exe,'--path','game','--windowed','--resolution','1920x1080','--disable-vsync','--script',str(script),'--',str(d)]
    with (d/'run.log').open('wb') as log:
        start=time.perf_counter()
        proc=sp.Popen(cmd,env=env,stdout=log,stderr=sp.STDOUT)
        n=Memory();n.size=ct.sizeof(n)
        while proc.poll() is None:
            if not getmem(int(proc._handle),ct.byref(n),n.size):
                if proc.poll() is None: raise ct.WinError(ct.get_last_error())
                break
            trace.append([round(time.perf_counter()-start,4),n.rss,n.peak])
            time.sleep(.1)
        code=proc.wait()
    (d/'rss.json').write_text(json.dumps(trace))
    text=(d/'run.log').read_text(encoding='utf8',errors='replace')
    print(run,'exit',code,'peak RSS bytes',max(i[2] for i in trace),[l for l in text.splitlines() if l.startswith(('BOOT ','DEVICE ','ERROR','SCRIPT ERROR'))][:8],flush=True)
    if code or 'BOOT plus5' not in text or 'ERROR:' in text:sys.exit(1)

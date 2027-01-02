import sys
s=open('/tmp/bt/h50.py').read();s=s[:s.index("exec(open('/tmp/h/park50.py')")].rstrip(';').replace('/tmp/bt/w49.pkl',sys.argv[1]);exec(s);sys.path.insert(0,'/tmp/h')
s=open('/tmp/h/list49.py').read()
if 'z' in sys.argv[3]: exec(s)
else: exec(s[:s.index('for _f in(')])
for f in sys.argv[4:]: 
    t0=time.time();exec(open('/tmp/h/'+f).read());print('==',f,round(time.time()-t0),flush=True)
pickle.dump(W,open(sys.argv[2],'wb'))

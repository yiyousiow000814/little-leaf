# 《窗灯亮了》 dusk theme. 3/4, 92 BPM, 64-bar loop + 2-bar intro. Lessons from 第一炉光: levelled piano, no cymbals, soft entry, exact loop.
import mido,random,subprocess,numpy as np
from scipy.io import wavfile
from scipy.signal import butter,sosfilt
from concurrent.futures import ThreadPoolExecutor
GAIN=13.0
random.seed(7); BPM=92; TPB=480; SF='/usr/share/sounds/sf3/MuseScore_General_Full.sf3'
N={'C':0,'C#':1,'D':2,'Eb':3,'E':4,'F':5,'F#':6,'G':7,'G#':8,'Ab':8,'A':9,'Bb':10,'B':11}
p=lambda s:N[s[:-1]]+12*(int(s[-1])+1)
Q={'M7':(0,4,7,11),'m7':(0,3,7,10),'7':(0,4,7,10),'':(0,4,7),'m6':(0,3,7,9),'6':(0,4,7,9)}
def ch(s):
    r=s[:2] if s[1:2] in('b','#') else s[:1]; return N[r],s[len(r):]
prog=('''C6 Am7 FM7 G7 Em7 Am7 Dm7 G7 CM7 C7 FM7 Fm6 Em7 Am7 Dm7 G7
Am7 Em7 FM7 CM7 Dm7 Am7 Dm7 G7 Am7 Em7 FM7 CM7 FM7 Em7 Dm7 G7
FM7 G7 Em7 Am7 Dm7 G7 CM7 C7 FM7 Fm6 Em7 Am7 Dm7 G7 C6 G7
C6 Am7 FM7 G7 Em7 Am7 Dm7 G7 CM7 C7 FM7 Fm6 Em7 Dm7 C6 G7''').split()
BARS=len(prog); assert BARS==64
# E-G-A-G motif, sits low and warm for piano, then the viola takes the next sentence
A='''E4:1 G4:1 A4:1|G4:3|A4:1 C5:1 A4:1|B4:2 G4:1|G4:1 B4:1 D5:1|C5:2 A4:1|F4:1 A4:1 C5:1|B4:3|
E4:1 G4:1 A4:1|G4:2 E4:1|A4:1 C5:1 E5:1|D5:2 C5:1|B4:2 G4:1|C5:2 A4:1|F4:1 E4:1 D4:1|D4:3'''
B='''C5:2 A4:1|G4:3|A4:1 C5:1 A4:1|G4:2 E4:1|F4:1 A4:1 D5:1|C5:3|A4:1 F4:1 E4:1|D4:3|
C5:2 A4:1|B4:2 G4:1|A4:1 C5:1 A4:1|G4:2 E4:1|A4:2 C5:1|B4:2 G4:1|F4:1 E4:1 D4:1|D4:3'''
C='''A4:1 C5:1 E5:1|D5:3|B4:1 D5:1 B4:1|C5:3|F4:1 A4:1 C5:1|B4:2 G4:1|E4:1 G4:1 B4:1|Bb4:3|
A4:1 C5:1 E5:1|D5:2 C5:1|B4:2 G4:1|C5:2 A4:1|F4:1 A4:1 F4:1|D4:2 B3:1|C4:3|-:3'''
D='''E4:1 G4:1 A4:1|G4:3|A4:1 C5:1 A4:1|B4:2 G4:1|G4:1 B4:1 D5:1|C5:2 A4:1|F4:1 A4:1 C5:1|B4:3|
E4:1 G4:1 A4:1|G4:2 E4:1|A4:1 C5:1 E5:1|D5:2 C5:1|B4:2 G4:1|F4:1 E4:1 D4:1|C4:3|-:2 D4:1'''
# piano answers only while the viola holds
R='-:3|-:1 E5:1 D5:1|-:3|-:3|-:3|-:1 E5:1 C5:1|-:3|-:1 F4:1 G4:1|-:3|-:3|-:3|-:3|-:3|-:3|-:3|-:1 B4:1 G4:1'
T={'piano':(0,0,60,104),'viola':(1,41,70,70),'left':(2,0,54,84),'bass':(3,32,64,78),'strings':(4,48,64,46),'cello':(5,42,48,56)}
ev={k:[] for k in T}; bad=[]
KEY={}
try: KEY=eval(open('key.txt').read())
except OSError: pass
def add(v,b,d,n,vel):
    x=((b-6)/3)%BARS if b>=6 else 0
    if v in('piano','left'): vel*=10**(KEY.get(n,0)/40)
    s=round(max(0,b)*TPB); ev[v].append([s,round((max(0,b)+d)*TPB),n,max(1,min(118,int(vel)))])
def line(v,start,txt,vel,off,leg):
    for i,bar in enumerate(txt.replace('\n','').split('|')):
        t=0.; r,q=ch(prog[start-1+i]); ok={(r+k)%12 for k in Q[q]}|{(r+2)%12}
        for tok in bar.split():
            n,d=tok.split(':'); d=float(d)
            if n!='-':
                if d>=2 and p(n)%12 not in ok: bad.append((v,start+i,n,prog[start-1+i]))
                w=vel(i) if callable(vel) else vel
                add(v,off+(start-1+i)*3+t+random.uniform(0,.02)-(.14 if v=='viola' else 0),d*leg,p(n),w+[0,3,5,2][i%4]+random.randint(-2,2))
            t+=d
        assert abs(t-3)<1e-6,(v,start+i,bar)
def voice(r,q,prev):
    best=None
    for base in range(48,58):
        ns=sorted(next(m for m in range(base,base+12) if m%12==(r+k)%12) for k in Q[q])
        c=sum(abs(a-b) for a,b in zip(ns,prev))+abs(sum(ns)/len(ns)-55)*1.5 if len(ns)==len(prev) else 50+abs(sum(ns)/len(ns)-55)
        if best is None or c<best[0]: best=(c,ns)
    return best[1]
def song(off):
    line('piano',1,A,lambda i:50+min(i,8)*1.5,off,1.0)
    line('viola',17,B,lambda i:62+min(i,6),off,1.0); line('piano',17,R,46,off,.98)
    line('viola',33,C,70,off,1.0); line('piano',49,D,lambda i:60-max(0,i-9)*1.3,off,1.0)
    prev=[52,55,57,60]
    for i,c in enumerate(prog):
        b=off+i*3; r,q=ch(c); v=prev=voice(r,q,prev); s=i//16; g=[0,2,5,0][s]+(-8+i if i<8 else 0)
        # the left hand: three broken-chord figures in turn, always ringing to the bar line
        fig=[((0,0),(1,1),(2,2)),((0,0),(1,2),(1.5,1),(2,3)),((0,1),(1,2),(2,3))][(0,1,0,2)[i%4] if s in(1,2) else (0,0,2,0)[i%4]]
        if i%8==7: fig=((0,0),(.5,1),(1,2),(1.5,3),(2,2),(2.5,1))   # keep phrase ends from emptying out
        for t,k in fig: add('left',b+t+random.uniform(0,.012),2.96-t,v[k%len(v)],43+g+(3 if t==0 else 0)+random.randint(-2,2))
        root=36+r%12; root-=12 if root>43 else 0
        add('bass',b,2.9 if i%4!=3 or s==0 else 1.95,root,50+g)
        if i%4==3 and s: 
            nx=36+ch(prog[(i+1)%BARS])[0]; nx-=12 if nx>43 else 0
            add('bass',b+2,.95,root+7 if root+7<=45 else root-5,42+g)
        if s in(1,2):
            for n in v[1:]: add('strings',b,3.04,n,44+(6 if s==2 else 0))
        if s==2 or (s==3 and i%16<14): cn=v[0] if (v[0]-r)%12!=11 else v[0]-4; add('cello',b,2.98,cn-12 if cn-12>=40 else cn,50 if s==2 else 40)
# ---- version 2: bars 1-16 rewritten, bars 17-64 are the version 1 notes untouched
PO='FM7 Em7 Dm7 G7 FM7 Em7 Am7 C7 FM7 G7 Em7 Am7 Dm7 Fm6 C6 G7'.split()
AO="""E4:1 G4:1 A4:1|G4:3|F4:1 A4:1 C5:1|B4:2 G4:1|A4:1 C5:1 E5:1|D5:2 B4:1|C5:2 A4:1|Bb4:2 G4:1|
A4:2 C5:1|B4:1 D5:1 B4:1|G4:2 B4:1|C5:3|A4:1 F4:1 E4:1|D4:1 F4:1 Ab4:1|G4:2 E4:1|D4:3"""
CO="""-:3|-:3|-:3|-:2 G3:1|A3:3|G3:2 E3:1|E3:2 G3:1|E3:3|F3:2 A3:1|B3:2 G3:1|G3:2 E3:1|E3:2 A3:1|F3:3|Ab3:2 F3:1|G3:3|F3:2 G3:1"""
KC=eval(open('k42.txt').read())
# version 3: the soft opening plays once. The loop runs bars 17-60 as in version 1, then a new tail that does not
# close, then a link where the cello takes over. Bars 9-16 of opening and link are the same notes.
PT='Em7 Am7 Dm7 G7'.split()
AT="B4:2 G4:1|A4:1 C5:1 E5:1|D5:2 A4:1|B4:1 G4:1 B4:1"
CT="E3:3|A3:2 E3:1|F3:3|F3:2 G3:1"
AL="""C5:3|-:1 G4:1 B4:1|A4:3|-:1 F4:1 G4:1|A4:3|-:1 B4:1 G4:1|E4:3|-:1 G4:1 E4:1|"""+'|'.join(AO.replace('\n','').split('|')[8:])
CL="""A3:2 C4:1|B3:3|A3:1 F3:1 A3:1|D4:2 B3:1|C4:2 E4:1|D4:2 B3:1|C4:2 A3:1|G3:2 Bb3:1|"""+'|'.join(CO.replace('\n','').split('|')[8:])
def part(off,prog_,mel,cel,seed,pv,cv,g,sv,calm=0):
    prev=[52,55,57,60]
    for i,c in enumerate(prog_):
        R=random.Random(seed(i)); r,q=ch(c); ok={(r+k)%12 for k in Q[q]}|{(r+2)%12}
        for name,txt in(('piano',mel),('cello',cel)):
            t=0.
            for tok in txt.replace('\n','').split('|')[i].split():
                n,d=tok.split(':'); d=float(d)
                if n!='-':
                    if p(n)%12 not in ok and d>=2: bad.append((name,i+1,n,c))
                    vel=pv(i) if name=='piano' else cv(i)*10**(KC.get(p(n),0)/40)
                    add(name,off+i*3+t+R.uniform(0,.02)*.15-((.3 if p(n)>=56 else .16) if name=='cello' else 0),d*(1.0 if name=='piano' else 1.06),p(n),vel+R.randint(-2,2))
                t+=d
            assert abs(t-3)<1e-6,(name,i+1)
        b=off+i*3; v=prev=voice(r,q,prev if i!=8 else [52,53,57,60])
        fig=((0,0),(.5,1),(1,2),(1.5,3),(2,2),(2.5,1)) if i%4==3 or i in(5,9,13) else ((0,0),(1,1),(1.5,2),(2,3)) if i%2 else ((0,0),(1,2),(2,3))
        if i<calm: fig=((0,0),(1,2),(2,3))   # plain quarter notes until the pulse is set
        for t,k in fig: add('left',b+t+R.uniform(0,.012)*.15,2.96-t,v[k%len(v)],43+g(i)+(3 if t==0 else 0)+R.randint(-2,2))
        root=36+r%12; root-=12 if root>43 else 0
        add('bass',b,2.9,root,48+g(i))
        if sv(i):
            for n in v[1:]: add('strings',b,3.04,n,sv(i))
late=lambda i:30+(i-8)*1.8
def pick(off):
    for t,n,vel in((1,'G4',44),(2,'B4',53)): add('viola',off+45+t-.16,1.04,p(n),vel)
def opening(off): pick(off); part(off,PO,AO,CO,lambda i:300+i,lambda i:50+min(i,8)*1.4+[0,3,4,1][i%4],lambda i:46+min(i,10)*1.6,lambda i:-6+min(i,6),lambda i:late(i) if i>=8 else 0,3)
def link(off): pick(off); part(off,PO,AL,CL,lambda i:300+i+(50 if i<8 else 0),lambda i:(54 if i<8 else 61.2)+[0,3,4,1][i%4],lambda i:66 if i<6 else 64-(i-5)*.8 if i<8 else 46+min(i,10)*1.6,lambda i:0,lambda i:late(i) if i>=8 else 36-.8*i)
def tail(off): part(off,PT,AT,CT,lambda i:400+i,lambda i:60+[0,3,4,2][i],lambda i:52+i*3,lambda i:1,lambda i:30+2*i)
STATE=[None]
def body(off):
    # same random state every time round, so each pass is identical
    if STATE[0] is None: random.seed(7); save={k:list(v) for k,v in ev.items()}; song(0); STATE[0]=random.getstate(); [ev.__setitem__(k,save[k]) for k in ev]
    random.setstate(STATE[0]); keep={k:list(v) for k,v in ev.items()}
    for k in ev: ev[k]=[]
    song(off-48); lo=round((off-.3)*TPB); hi=round((off+132-.3)*TPB)
    for k in ev: ev[k]=keep[k]+[e for e in ev[k] if lo<=e[0]<hi]
    tail(off+132); link(off+144)
def clean(e):
    out=[]; by={}
    for a,z,n,v in sorted(e): by.setdefault(n,[]).append([a,z,v])
    for n,l in by.items():
        for i,(a,z,v) in enumerate(l):
            if i+1<len(l): z=min(z,l[i+1][0]-6)
            out+=[(a,1,n,v),(max(a+20,z),0,n,0)]
    return sorted(out)
def write(fn,reps,only=None):
    random.seed(7)
    for k in ev: ev[k]=[]
    for j,(n,l) in enumerate((('A2',6),('E3',5),('C4',4),('G2',3),('D3',2),('B3',1),('F3',1))): add('left',min(j,5),l if j>2 else 3-j,p(n),36+j)
    add('bass',0,2.9,33,38); add('bass',3,2.9,31,40)
    opening(6)
    for r in range(reps): body(54+r*192)
    m=mido.MidiFile(ticks_per_beat=TPB); t0=mido.MidiTrack(); m.tracks.append(t0)
    t0+= [mido.MetaMessage('set_tempo',tempo=mido.bpm2tempo(BPM)),mido.MetaMessage('time_signature',numerator=3,denominator=4)]
    for k,(c,pr,pan,vol) in T.items():
        if only and (k=='viola')!=(only=='viola'): continue
        t=mido.MidiTrack(); m.tracks.append(t); t.append(mido.MetaMessage('track_name',name=k)); t.append(mido.Message('program_change',channel=c,program=pr))
        for cc,val in((10,pan),(7,vol),(91,62)): t.append(mido.Message('control_change',channel=c,control=cc,value=val))
        last=0
        for tm,on,n,vel in clean(ev[k]): t.append(mido.Message('note_on' if on else 'note_off',channel=c,note=n,velocity=vel,time=tm-last)); last=tm
    m.save(fn)
def ren(mid,out): subprocess.run(f'fluidsynth -ni -q -g 0.6 -r 48000 -O float -T wav -F {out}.raw.wav {SF} {mid} && ffmpeg -v error -y -i {out}.raw.wav -c:a pcm_f32le {out}',shell=True,check=True)
if __name__=='__main__':
    write('one.mid',1); print('long non-chord notes',bad); write('va.mid',3,'viola'); write('rest.mid',3,'rest')
    with ThreadPoolExecutor(2) as e: list(e.map(lambda q:ren(*q),(('va.mid','va.wav'),('rest.mid','rest.wav'))))
    sr,x=wavfile.read('rest.wav'); _,v=wavfile.read('va.wav')
    lo=sosfilt(butter(2,1500,fs=sr,output='sos'),v,axis=0); v=lo+(v-lo)*.4     # soften the viola's top
    n=max(len(x),len(v)); x=np.pad(x,((0,n-len(x)),(0,0)))+np.pad(v,((0,n-len(v)),(0,0)))*.95
    L=round(BARS*3*60/BPM*sr); I=round(54*60/BPM*sr)
    full=x[:I+2*L].copy(); full*=.62*GAIN
    loop=full[I+L:I+2*L].copy(); z=int(.4*sr); u=np.linspace(0,1,z)[:,None]; loop[-z:]=loop[-z:]*(1-u)+full[I+L-z:I+L]*u
    w=lambda f,d:wavfile.write(f,sr,(np.clip(d,-1,1)*32767).astype(np.int16))
    print('loop s',L/sr,'intro s',I/sr); w('loop.wav',loop); it=full[:I].copy(); z2=int(.3*sr); u2=np.linspace(0,1,z2)[:,None]; it[-z2:]=it[-z2:]*(1-u2)+loop[-z2:]*u2; w('intro.wav',it); print('intro step',abs(loop[0]-it[-1]).max(),'intro end cut',abs(it-full[:I]).max()); full=np.concatenate([it,loop,loop])
    fo=full.copy(); n=5*sr; fo[-n:]*=np.linspace(1,0,n)[:,None]; w('full.wav',fo)
    k=12*sr; j=np.concatenate([loop[-k:],loop[:k]]); f=sr//2; j[:f]*=np.linspace(0,1,f)[:,None]; j[-sr:]*=np.linspace(1,0,sr)[:,None]; w('join.wav',j)

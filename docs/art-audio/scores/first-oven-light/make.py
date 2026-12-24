import pickle
ST=[]
import mido,random,subprocess,sys,numpy as np
from scipy.io import wavfile
random.seed(11); BPM=120; TPB=480
N={'C':0,'C#':1,'Db':1,'D':2,'Eb':3,'E':4,'F':5,'F#':6,'G':7,'G#':8,'Ab':8,'A':9,'Bb':10,'B':11}
p=lambda s:N[s[:-1]]+12*(int(s[-1])+1)
# quality -> comping intervals (rootless-ish)
Q={'M9':(4,7,11,2),'m9':(3,7,10,2),'13':(4,10,2,9),'7':(4,7,10,2),'7b9':(4,7,10,1),'m7':(3,7,10,2),'m6':(3,7,9,2),'h':(3,6,10,0),'6':(4,7,9,2),'':(0,4,7)}
def ch(s):
    r=s[:2] if s[1:2] in('b','#') else s[:1]; return N[r],s[len(r):]
prog=('''C Am7 Dm7 G7 Em7 Am7 Dm7 G7 C C7 FM9 Fm6 Em7 A7 Dm7,G7 C
CM9 Am9 Dm9 G13 Em7 A7 Dm9 G7 CM9 C7 FM9 Fm6 Em7 A7 Dm7,G7 C6
FM9 CM9 Dm9 G7 FM9 CM9 Dm9 G7 Am9 Em7 FM9 CM9 FM9 Em7 Dm9 G7
CM9 Am9 Dm9 G7 CM9 Am9 Dm9 G7 FM9 G7 Em7 Am9 Dm9 G7 CM9 G7
CM9 FM9 CM9 FM9 Am9 Em7 Dm9 G7
C Am7 Dm7 G7 Em7 Am7 Dm7 G7 C C7 FM9 Fm6 Em7 A7 Dm7,G7 C,G7''').split()
A='''E5:1 G5:1 A5:1|G5:2 -:.5 E5:.5|F5:1 A5:1 C6:.5 A5:.5|B5:1.5 A5:.5 G5:1|G5:1 B5:1 D6:1|C6:1.5 B5:.5 A5:1|A5:.5 F5:.5 E5:1 D5:1|D5:2 -:1|
E5:1 G5:1 A5:1|Bb5:2 G5:.5 E5:.5|A5:1 C6:1 E6:1|D6:1.5 C6:.5 Ab5:1|G5:2 E5:1|C#5:.5 E5:.5 G5:1 A5:1|F5:1 E5:.5 D5:.5 B4:1|C5:2 -:1'''
A2='''E4:1.5 G4:.5 A4:1|G4:1.5 E4:.5 C4:1|F4:.5 G4:.5 A4:1 C5:1|B4:2 A4:.5 G4:.5|B4:1 G4:.5 B4:.5 D5:1|C#5:2 A4:1|F4:1 A4:.5 C5:.5 E5:1|D5:1.5 B4:.5 G4:1|
E4:1.5 G4:.5 A4:1|Bb4:1 C5:1 E5:1|E5:1 C5:.5 A4:.5 F4:1|Ab4:1.5 C5:.5 D5:1|E5:2 D5:.5 B4:.5|C#5:1 A4:1 G4:1|F4:1 A4:.5 D5:.5 B4:1|C5:2.5 -:.5'''
F2='-:3|-:1.5 E5:.5 G5:.5 B5:.5|-:3|-:2 D6:.5 B5:.5|-:3|-:3|-:3|-:1 G5:.5 A5:.5 B5:1|-:3|-:3|-:3|-:1 F5:.5 Ab5:.5 C6:1|-:3|-:3|-:3|-:1 E5:.5 G5:.5 C6:1'
B='''A5:1 C6:1 A5:1|G5:2 E5:1|F5:1 A5:1 F5:1|D5:2.5 -:.5|A5:1 C6:1 D6:1|E6:2 C6:1|A5:1 G5:1 F5:1|G5:2.5 -:.5|
E5:1 A5:1 C6:1|B5:2 G5:1|A5:1 C6:1 A5:1|G5:2 E5:1|F5:1 A5:1 C6:1|B5:2 G5:1|F5:1 E5:1 D5:1|D5:2.5 -:.5'''
C='''E5:1 G5:1 A5:1|G5:2.5 -:.5|F5:1 A5:1 C6:1|B5:2.5 -:.5|E5:1 G5:1 A5:1|C6:2.5 -:.5|A5:1 F5:1 E5:1|D5:2.5 -:.5|
A5:1 G5:1 F5:1|B5:2 G5:1|G5:1 B5:1 G5:1|A5:2 E5:1|F5:1 A5:1 F5:1|D5:2 B4:1|C5:2.5 -:.5|-:3'''
Y='-:3|-:1 E5:.5 G5:.5 B5:1|-:3|-:1 D6:.5 B5:.5 G5:1|-:3|-:1 E6:.5 D6:.5 C6:1|-:3|-:1 F5:.5 G5:.5 B5:1|-:3|-:3|-:3|-:3|-:3|-:3|-:1 E5:.5 G5:.5 C6:1|B5:1 G5:1 D5:1'
D='E5:1 G5:1 A5:1|G5:3|E5:1 G5:1 B5:1|A5:3|C6:1 B5:1 A5:1|G5:2 E5:1|F5:1 A5:1 C6:1|B5:2 -:1'
X='-:3|-:1 C6:.5 D6:.5 E6:1|-:3|-:1 D6:1 B5:1|-:3|-:2 E6:1|-:3|-:1 F6:.5 E6:.5 D6:1|-:3|-:3|-:3|-:2 F6:1|-:3|-:3|-:3|-:3'
BARS=len(prog); assert BARS==88
T={'piano':(0,0,58,112),'clarinet':(1,71,80,60),'flute':(2,73,74,74),'vibes':(3,11,44,96),'guitar':(4,24,30,74),'bass':(5,32,64,86),'strings':(6,48,64,70),'drums':(9,40,64,46)}
ev={k:[] for k in T}
sw=lambda t:int(t)+(.62 if abs(t%1-.5)<.01 else t%1)
KEY={59: 1.6, 60: 0.5, 61: 0.4, 62: 1.3, 63: 1.3, 64: 0.2, 65: 1.1, 66: 0.0, 67: -0.1, 68: -0.1, 69: 0.8, 70: -1.3, 71: -0.4, 72: -3, 73: -3, 74: -2.6, 75: -2.7, 76: -2.8, 77: -2.9, 78: 0.1, 79: -0.0, 80: 6.9, 81: 7.8, 82: -0.3, 83: -0.3, 84: 3.6, 85: 3.5}
def add(v,b,d,n,vel):
    if v=='drums' and n in (44,51): return   # no ride cymbal, no hi-hat
    x=((b-6)/3)%BARS if b>=6 else 0
    if x>=82: vel*=1-.42*(x-82)/6
    if v=='piano': vel=vel*10**(KEY.get(n,0)/40)
    b=max(0,b); ev[v].append((round(b*TPB),1,n,max(1,min(120,int(vel))))); ev[v].append((round((b+max(d,.08))*TPB),0,n,0)); k9=(n,round(b*TPB)); want[(v,)+k9]=max(want.get((v,)+k9,0),round((b+max(d,.08))*TPB))
bad=[]
def line(v,start,txt,vel,off,leg=.95):
    for i,bar in enumerate(txt.replace('\n','').split('|')):
        t=0.
        r,q=ch(prog[start-1+i].split(',')[0]); ok={(r+k)%12 for k in Q[q]}|{r}
        for tok in bar.split():
            n,d=tok.split(':');d=float(d)
            if n!='-':
                if d>=1.5 and t<2 and p(n)%12 not in ok: bad.append((v,start+i,n,prog[start-1+i]))
                a,z=sw(t),sw(t+d); ph=[0,4,7,3][i%4]
                add(v,off+(start-1+i)*3+a+random.uniform(0,.015),(z-a)*leg,p(n),vel+ph+(4 if t%1 else 0)*(1 if t%1 else 0)+random.randint(-4,4))
            t+=d
        assert abs(t-3)<1e-6,(v,start+i,bar)
def voice(r,q,prev):
    best=None
    pcs=[(r+k)%12 for k in Q[q]]
    for base in range(50,62):
        ns=sorted(next(m for m in range(base,base+12) if m%12==c) for c in pcs)
        cost=sum(abs(a-b) for a,b in zip(ns,prev)) + abs(sum(ns)/len(ns)-59)
        if best is None or cost<best[0]: best=(cost,ns)
    return best[1]
def sec(b): return 'A' if b<=16 else 'A2' if b<=32 else 'B' if b<=48 else 'C' if b<=64 else 'D' if b<=72 else 'A3'
ST=pickle.load(open('st.pkl','rb'))
def LOAD(t): random.setstate(ST.pop(0))
want={}
def song(off):
    a=A.replace('\n','').split('|'); low=lambda t:t.replace('5:','4:').replace('6:','5:')
    up=low('|'.join(a[:4])).split('|')+'G4:1 B4:1 D5:1|C5:1.5 B4:.5 A4:1|A4:1 D5:1 F5:1|G5:1.5 F5:.5 D5:1'.split('|')
    for q,bb in enumerate(up): line('piano',q+1,bb,38+3.6*q-[0,4,7,3][0]+[0,2,3,1][q%4],off,1.02)
    LOAD('m'); line('piano',9,'|'.join(a[8:]),66,off); line('clarinet',17,A2,72,off,.98); line('piano',17,F2,58,off); line('flute',33,B,74,off,.98)
    line('vibes',49,C,76,off,1.0); line('piano',49,Y,56,off); line('vibes',65,D,70,off,1.0); line('piano',73,A[:A.rindex('|')]+'|C5:1 G4:1 D4:1',78,off); line('flute',73,X,60,off,.95)
    prev=[52,55,59,62]; pats=[[(1,.7),(2,.6)],[(1.5,.9)],[(1,.5),(2.5,.4)],[(0,.8),(1.5,.8)]]
    for i,c in enumerate(prog):
        if i==8: LOAD('b')
        bar=i+1; s=sec(bar); b=off+i*3; cs=c.split(','); nxt=ch(prog[(i+1)%BARS].split(',')[0])[0]
        r,q=ch(cs[0]); v=prev=voice(r,q,prev)
        r2,q2=ch(cs[-1]); v2=voice(r2,q2,prev) if len(cs)>1 else v
        dens={'A':-22+18*min(1,i/8) if i<8 else -4,'A2':0,'B':-2,'C':-3,'D':0,'A3':3}[s]
        if s=='D' or (s=='B' and i%2==0):      # rolling arpeggio
            for j,k in enumerate((0,1,2,3,2,1)): add('guitar',b+sw(j*.5),.9,(v2 if j>=4 else v)[k]+(12 if s=='D' and k==3 else 0),52+random.randint(-4,4))
        else:
            pt=pats[0] if bar<=8 else pats[random.choice([0,1,2,3] if s=='A3' else [0,0,1])]
            for qi,(t,d) in enumerate(pt):
                d=((sw(pt[qi+1][0]) if qi+1<len(pt) else 3)-sw(t))/.8*.98
                for k,n in enumerate(v2 if t>=2 else v): add('guitar',b+sw(t)+k*.012,d*.8,n,54+dens+random.randint(-5,5))
        root=36+(r-36)%12; root=root-12 if root>43 else root
        if root<28: root+=12
        root2=(root+(r2-r)%12) if len(cs)>1 else root
        if s=='D': add('bass',b,2.6,root,58)
        elif s in('A',) and bar<=8 or bar%4==1: add('bass',b,1.9,root,42+3.5*(bar-1) if bar<=8 else 70); add('bass',b+2,.8,root+7 if len(cs)==1 else root2,42 if bar<=4 else 58)
        else:
            third=root+(3 if 'm' in q or q=='h' else 4); app=root+((nxt-root-1)%12 if random.random()<.5 else (nxt-root+1)%12)
            if app-root>8: app-=12
            for j,n in enumerate((root,random.choice([third,root+7]) ,app if len(cs)==1 else root2)): add('bass',b+j,.88,n if n>=28 else n+12,[72,58,62][j]+dens)
        if s in('B','A3') :
            for n in v[1:]: add('strings',b,2.95 if len(cs)==1 else 1.9,n+(12 if s=='A3' else 0),46+(6 if s=='B' and bar>=41 else 0))
        if s in('A2','B','C','A3') or (s=='A' and bar>8):
            soft=-10 if s in('A','B') else 0
            add('drums',b,.2,51,50+soft); add('drums',b+1,.1,44,46+soft); add('drums',b+1,.2,51,40+soft); add('drums',b+sw(1.5),.1,51,32+soft); add('drums',b+2,.2,51,44+soft)
            if bar!=88 and (s=='A3' or bar%2==0): add('drums',b+random.choice([1.62,2,2.62]),.1,38,38+soft)
            if bar%8==0 and bar!=88: add('drums',b+2,.1,38,52+soft); add('drums',b+2.62,.1,38,58+soft)
def clean(k,evs):
    out=[]
    ns=[];act={}
    for tm,o,n,v in sorted(evs):
        if o: 
            if n in act: ns.append([act[n][0],tm-6,n,act[n][1]])
            act[n]=(tm,v,)
        elif n in act and tm>act[n][0] and want.get((k,n,act[n][0]),tm)<=tm: ns.append([act[n][0],tm,n,act[n][1]]); del act[n]
    for a,z,n,v in ns: out+= [(a,1,n,v),(max(a+20,z),0,n,0)]
    return sorted(out)
def write(fn,reps):
    for k in ev: ev[k]=[]
    for j,n in enumerate(('C3','G3','C4','E4','C4','G3','B2','G3','B3','D4','B3','G3')): add('guitar',sw(j*.5),.95,p(n),38+j//3)
    add('bass',0,2.7,36,42); add('bass',3,2.5,31,44)
    for r in range(reps): song(6+r*BARS*3)
    m=mido.MidiFile(ticks_per_beat=TPB); t0=mido.MidiTrack(); m.tracks.append(t0)
    t0.append(mido.MetaMessage('set_tempo',tempo=mido.bpm2tempo(BPM))); t0.append(mido.MetaMessage('time_signature',numerator=3,denominator=4))
    for k,(c,pr,pan,vol) in T.items():
        t=mido.MidiTrack(); m.tracks.append(t); t.append(mido.MetaMessage('track_name',name=k)); t.append(mido.Message('program_change',channel=c,program=pr))
        for cc,val in((10,pan),(7,vol),(91,50)): t.append(mido.Message('control_change',channel=c,control=cc,value=val))
        last=0
        for tm,on,n,vel in clean(k,ev[k]): t.append(mido.Message('note_on' if on else 'note_off',channel=c,note=n,velocity=vel,time=tm-last)); last=tm
    m.save(fn)
write('one.mid',1); print('long non-chord notes',bad); random.seed(11); write('two.mid',3)
def ren(mid,out): subprocess.run(f'fluidsynth -ni -q -g 0.6 -r 48000 -O float -T wav -F r.wav /usr/share/sounds/sf3/MuseScore_General_Full.sf3 {mid} && ffmpeg -v error -y -i r.wav -c:a pcm_f32le {out}',shell=True,check=True)
ren('two.mid','r2.wav'); sr,x=wavfile.read('r2.wav'); L=int(BARS*3*60/BPM*sr); I=int(6*60/BPM*sr)
full=x[:I+2*L].copy(); g=10**(-2/20)/abs(full).max(); full*=g
loop=full[I+L:I+2*L].copy(); z=int(.4*sr); u=np.linspace(0,1,z)[:,None]; loop[-z:]=loop[-z:]*(1-u)+full[I+L-z:I+L]*u; w=lambda f,d:wavfile.write(f,sr,(np.clip(d,-1,1)*32767).astype(np.int16))
print('loop s',L/sr,'seam',abs(loop[0]-loop[-1]).max())
fo=full.copy(); n=5*sr; fo[-n:]*=np.linspace(1,0,n)[:,None]; w('full.wav',fo)
w('loop.wav',loop); w('intro.wav',full[:I])
k=12*sr; j=np.concatenate([loop[-k:],loop[:k]]); f=sr//2; j[:f]*=np.linspace(0,1,f)[:,None]; j[-sr:]*=np.linspace(1,0,sr)[:,None]; w('join.wav',j)

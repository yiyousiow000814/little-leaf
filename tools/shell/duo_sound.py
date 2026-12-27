"""Short original foley loops for the two buildings. Also print a camera sync mix."""
import json,os,wave
from pathlib import Path
import numpy as np
from scipy.signal import butter,sosfilt
from duo_views import film,mark,out
R=24000
N=8*R
rnd=np.random.default_rng(2488)
t=np.arange(N)/R
def hiss(lo,hi):
 y=sosfilt(butter(2,[lo,hi],fs=R,btype='bandpass',output='sos'),rnd.normal(size=N))
 return y/y.std()
def tap(dst,s,g,f,tau):
 u=t[:int(tau*6*R)]
 idx=(int(s*R)+np.arange(len(u)))%N
 dst[idx]+=g*(np.sin(6.283*u*f)*np.exp(-u/tau)+.6*rnd.normal(size=len(u))*np.exp(-u*4/tau))*np.minimum(u*4000,1)
surf=(.016*hiss(80,430)+.007*hiss(370,2150))*(.81-.26*np.cos(4*np.pi*t/8)+.17*np.sin(6*np.pi*t/8))
fire=.012*hiss(116,680)+.003*hiss(1850,5810)
for s in rnd.uniform(0,8,69):tap(fire,s,rnd.uniform(.013,.17),rnd.uniform(330,2300),rnd.uniform(.001,.009))
tumble=(.011*hiss(250,1420)+.003*hiss(770,6470))*(1+.33*np.sin(12*np.pi*t/8))
for s in rnd.uniform(0,8,680):tap(tumble,s,rnd.uniform(.003,.038),rnd.uniform(552,3800),.003)
press=np.zeros(N)
for j in range(6):
 s=(j+.5)/.75
 tap(press,s-.056,.044,219,.02)
 tap(press,s,.203,123,.047)
 tap(press,s+.003,.104,783,.021)
 tap(press,s+.009,.065,1941,.039)
 tap(press,s+.23,.051,388,.031)
for a in [surf,fire,tumble]:
 a[:96]*=np.linspace(0,1,96)
 a[-96:]*=np.linspace(1,0,96)
sources=[(surf,0,(-4,2,1),21),(fire,0,(0,5,1),12),(press,1,(-1.76,1,1),10),(tumble,1,(4,6,1),10)]
game=Path('game/shell')
manifest=[]
mix=np.zeros(sum(p[0] for p in film)*R)
with (game/'workshop.bin').open('wb') as f:
 for a,i,at,d in sources:
  loc=mark(i,at)
  manifest.append([loc,d])
  f.write(np.rint(a*32767).astype('<i2').tobytes())
  gain=[];idx=0
  for dur,start,_,end,*rest in film:
   pos=np.linspace(start,end,num=dur*90,endpoint=False)
   length=np.linalg.norm(pos-loc,axis=1)
   gain.extend(np.clip(1-length/d,0,1)*np.minimum(1,3/np.maximum(length,.1)))
  gain=np.interp(np.arange(len(mix))/R*90,np.arange(len(gain)),gain)
  mix+=np.resize(a,len(mix))*sosfilt(butter(2,6,fs=R,output='sos'),gain)
(game/'workshop.json').write_text(json.dumps(manifest))
# On the last cut use the two in-game WAVs, triggered at the local door and pulley.
for name,ats,level in [('curtain',[94.21],.26),('lift',[100.65,106.16],.13)]:
 pcm=np.frombuffer((out/(name+'.pcm')).read_bytes(),'<i2')/32768.
 for sec in ats:
  i=round(R*sec)
  mix[i:i+len(pcm)]+=level*pcm
mix[-R:]*=np.linspace(1,0,R)
mix*=.84/np.max(abs(mix))
with wave.open(str(out/'ambient.wav'),'wb')as f:
 f.setparams((1,2,R,0,'NONE','NONE'));f.writeframes(np.rint(mix*32767).astype('<i2').tobytes())

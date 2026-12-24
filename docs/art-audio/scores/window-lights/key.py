# piano level per key at a soft velocity, relative to a smooth trend
import mido,subprocess,numpy as np
from scipy.io import wavfile
SF='/usr/share/sounds/sf3/MuseScore_General_Full.sf3'
m=mido.MidiFile(ticks_per_beat=480); t=mido.MidiTrack(); m.tracks.append(t); t.append(mido.Message('program_change',program=0)); R=range(40,84)
for n in R: t.append(mido.Message('note_on',note=n,velocity=55,time=480)); t.append(mido.Message('note_off',note=n,velocity=0,time=1440))
m.save('k.mid'); subprocess.run(f'fluidsynth -ni -q -R 0 -C 0 -g 0.6 -r 48000 -O float -T wav -F k.raw.wav {SF} k.mid; ffmpeg -v error -y -i k.raw.wav -c:a pcm_f32le k.wav',shell=True)
sr,x=wavfile.read('k.wav'); y=x.mean(1); l=[]
for i,n in enumerate(R): s=int((.5+2*i)*sr); q=y[s:s+int(.6*sr)]; l.append(20*np.log10(np.sqrt((q**2).mean())+1e-9))
l=np.array(l); f=np.poly1d(np.polyfit(list(R),l,2))(list(R)); d=f-l
print('raw neighbour jump max',abs(np.diff(l)).max().round(1)); open('key.txt','w').write(repr({n:round(float(np.clip(v,-6,6)),1) for n,v in zip(R,d)}))

# viola level and brightness per note, held 1.2 s
import mido,subprocess,numpy as np,sys
from scipy.io import wavfile
SF='/usr/share/sounds/sf3/MuseScore_General_Full.sf3'
pr=int(sys.argv[1]); tag=f'v{pr}'
m=mido.MidiFile(ticks_per_beat=480); t=mido.MidiTrack(); m.tracks.append(t); t.append(mido.Message('program_change',program=pr)); R=range(57,78)
for n in R: t.append(mido.Message('note_on',note=n,velocity=68,time=480)); t.append(mido.Message('note_off',note=n,velocity=0,time=1440))
m.save(tag+'.mid'); subprocess.run(f'fluidsynth -ni -q -R 0 -C 0 -g 0.6 -r 48000 -O float -T wav -F {tag}.raw.wav {SF} {tag}.mid; ffmpeg -v error -y -i {tag}.raw.wav -c:a pcm_f32le {tag}.wav',shell=True)
sr,x=wavfile.read(tag+'.wav'); y=x.mean(1); l=[];b=[];a=[]
for i,n in enumerate(R):
    s=int((.5+2*i)*sr); q=y[s:s+int(1.2*sr)]; l.append(20*np.log10(np.sqrt((q**2).mean())+1e-9)); F=np.abs(np.fft.rfft(q*np.hanning(len(q))))**2; f=np.fft.rfftfreq(len(q),1/sr); b.append((F*f).sum()/F.sum())
    e=np.array([np.sqrt((q[k*480:(k+1)*480]**2).mean()) for k in range(100)]); a.append(int(np.argmax(e>.7*e.max())*10))
print(pr,'level',np.round(l).astype(int).tolist(),'\n  bright',np.round(b).astype(int).tolist(),'\n  attack ms',a)
f=np.poly1d(np.polyfit(list(R),l,1))(list(R)); open(f'k{pr}.txt','w').write(repr({n:round(float(np.clip(v,-6,6)),1) for n,v in zip(R,f-np.array(l))}))

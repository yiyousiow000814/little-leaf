# In-run analysis only; launch after align_audio.py checks BGM against decoded source.
import json, sys
from pathlib import Path
import numpy as np
from scipy.signal import correlate
rate = 44100
root = Path(sys.argv[1])
def gain(bus):
    return 0.0 if bus['muted'] else 10.0 ** (bus['fader_db']/20.0)
def aligned_offset(x, y, start, length, radius=2048):
    # Return offset mapping x index i to y index i + offset.
    ref = x[start:start+length, 0]
    span = y[start-radius:start+length+radius, 0]
    assert len(ref) == length and len(span) == length+radius*2
    running = np.r_[0., np.cumsum(span**2)]
    norm = np.sqrt(np.maximum(1e-20, np.dot(ref,ref)*(running[length:]-running[:-length])))
    c = correlate(span, ref, mode='valid') / norm
    best = int(np.argmax(c))
    return best-radius, float(c[best])
def db(x):
    return 20*np.log10(np.maximum(1e-12, x))
def rms_windows(x, step=2205):
    return np.sqrt(np.mean(x[:len(x)//step*step].reshape(-1,step,2)**2,axis=(1,2)))
for arm in ('sfx-on','sfx-off'):
    result = root / ('synthetic-'+arm) / 'result'
    report = json.loads(next(l.split('BUSY_AUDIO_RESULT ',1)[1] for l in (result/'run.log').read_text().splitlines() if 'BUSY_AUDIO_RESULT ' in l))
    meta = report['bus_audio']
    raw = {b:np.fromfile(result/(b.lower()+'.f32'),dtype='<f4').reshape(-1,2).astype('d') for b in meta}
    assert all(len(raw[b]) == meta[b]['frames'] for b in raw)
    # Godot 4.6.3 runs taps before faders; BGM and SFX faders affect contribution to Master input.
    bgm, sfx, master = (raw[b] * gain(meta[b]) for b in ('BGM','SFX','Master'))
    # 0.09 to 0.59s has no cleanup sound (first trigger is after 1.15 simulated secs).
    bm, bm_corr = aligned_offset(bgm, master, 4096, 22050)
    t0, t1 = 4096, min(len(bgm),len(master)-bm,len(sfx))-4096
    b = bgm[t0:t1]
    m = master[t0+bm:t1+bm]
    # Infer alignment from the independent SFX capture and the Master-with-BGM-subtracted.
    residual = m - b*gain(meta['Master'])
    if arm == 'sfx-on' and bm_corr>.99:
        active = np.flatnonzero(np.max(abs(residual),axis=1)>0.005)
        if len(active):
            # Entire residual waveform for robust clock match; sum channels not needed.
            a0=min(max(t0+int(active[0])-1024,t0),t1-22050)
            off, s_corr = aligned_offset(np.pad(residual,((t0,0),(0,0))),sfx,a0,22050)
        else:
            off,s_corr = 0,0.0
        s = sfx[t0+off:t1+off]*gain(meta['Master'])
        delta = m - b*gain(meta['Master']) - s
        br,sr = rms_windows(b*gain(meta['Master'])),rms_windows(s)
        both = (db(br)>-60) & (db(sr)>-55)
        comparison = dict(sfx_alignment_samples=off,sfx_alignment_correlation=s_corr)
        if s_corr>.95:
            comparison.update(windows_sfx_gt_bgm_10db=int(np.sum(both & (db(sr)-db(br)>10))),
                              windows_sfx_audible=int(np.sum(db(sr)>-55)),
                              master_reconstruction_rms_dbfs=float(db(np.sqrt(np.mean(delta**2)))))
    else:
        comparison = dict(master_minus_bgm_rms_dbfs=float(db(np.sqrt(np.mean(residual**2)))))
    print(json.dumps(dict(arm=arm, master_alignment_samples=bm, master_alignment_correlation=bm_corr, **comparison)))

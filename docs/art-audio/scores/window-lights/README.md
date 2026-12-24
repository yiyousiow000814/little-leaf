# 《窗灯亮了》 Window Lights, version 5

Original dusk theme for the [dusk entry](../../../roadmap.md#atlas-score) in the
roadmap. The owner listened to several versions and chose this one on 2026-12-25
(UTC+8). This folder preserves the delivered files byte for byte. No runtime
copy, catalog entry or playback code is added.

## Files

| File | Contents | Name written by `make.py` |
|---|---|---|
| `窗灯亮了-第五版-开头.wav` | Opening, 35.2 s (1,690,435 samples), meant to play once | `intro.wav` |
| `窗灯亮了-第五版-循环.wav` | Loop, 125.2 s (6,010,435 samples) | `loop.wav` |
| `窗灯亮了-第五版-连放两遍.mp3` | Audition: opening and two cycles, faded over the last 5 s | `full.wav` before encoding |
| `窗灯亮了-第五版-接口试听.mp3` | Audition: 1:45 to 3:20 of the same sequence, loop point at 55.4 s | Not written by the script |
| `窗灯亮了-第五版.mid` | Editable performance, opening and one cycle | `one.mid` |
| `make.py` | Composition, render and mix script | |
| `key.txt`, `k42.txt` | Per-note level corrections for piano and cello, read by `make.py` | |
| `key.py`, `vk.py` | Scripts that measured those corrections (`vk.py 42` for the cello) | |
| `SOUNDFONT-LICENSE.txt` | Notice of the MuseScore_General soundfont | |

Both WAV files are 48 kHz, 16-bit stereo. All four audio files also carry an
embedded content-credentials (C2PA) record, which `make.py` does not write.
[SHA256SUMS.txt](SHA256SUMS.txt) lists the eleven delivered files.

## Music

3/4 at 92 BPM, in C major: an 18-bar opening and a 64-bar loop. Piano leads the
opening over cello and bass, and strings join late in it. In the loop, viola
takes the melody first with the piano answering, piano takes it back at loop bar
33, and a cello passage leads round to the start. The loop has no closing cadence
or fade. There are no plucked strings and no percussion.

The roadmap sketch says 96 BPM and shares bar positions with the morning theme,
so that one can hand over to the other at the next phrase. This piece does not
meet that: [First Oven Light 5D](https://github.com/yiyousiow000814/little-leaf/pull/761)
is 120 BPM with a 132 s loop. The sketch is left as written. Switching between
the two needs the fade at a phrase end that the roadmap describes for different
tempos.

## Rebuild

Run `make.py` in a copy of this folder: it reads `key.txt` and `k42.txt` from the
current directory and writes its output there. It needs Python with mido, NumPy
and SciPy, plus FluidSynth, FFmpeg and `MuseScore_General_Full.sf3` at the path in
the script. The soundfont is not included, and the FluidSynth and soundfont
versions of the original render were not recorded.

The note-writing part was rerun on 2026-12-25 (UTC+8) and reproduced the MIDI
file exactly. The audio was not rendered again.

## Checks and known limits

- **Joins:** opening into loop and loop into loop are both continuous. The step
  at each join is 12 of 32,768, below the median step of about 195 around it.
- **Auditions:** both MP3s match the two WAV files played in sequence, apart from
  encoding and the fades at their ends.
- **Listening:** the audition holds two cycles. The three-cycle check in the
  [Audio Bible](../../AUDIO_BIBLE.md#loop-acceptance-and-evidence) is not recorded.
- **In the game:** not imported, played or balanced against sound effects.

## Licence

Rendered with MuseScore_General (MIT, with public-domain and CC0 parts). Its full
notice is in [SOUNDFONT-LICENSE.txt](SOUNDFONT-LICENSE.txt). It covers the
soundfont and sets no licence for this composition or recording.

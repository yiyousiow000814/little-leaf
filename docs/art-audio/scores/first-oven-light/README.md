# 《第一炉光》 First Oven Light, version 5D

Original morning café theme for the
[clear-morning bakery entry](../../../roadmap.md#atlas-score) in the roadmap.
The owner listened to several versions and chose this one on 2026-12-25 (UTC+8).
This folder preserves the delivered files byte for byte. No runtime copy,
catalog entry or playback code is added.

## Files

| File | Contents | Name written by `make.py` |
|---|---|---|
| `第一炉光-5D版-循环.wav` | Loop, 132 s (6,336,000 samples) | `loop.wav` |
| `第一炉光-5D版-前奏.wav` | Intro, 3 s (144,000 samples), meant to play once | `intro.wav` |
| `第一炉光-5D版-连放两遍.mp3` | Audition: intro and two cycles, faded over the last 5 s | `full.wav` before encoding |
| `第一炉光-5D版-接口试听.mp3` | Audition: 12 s on each side of the loop point | `join.wav` before encoding |
| `第一炉光-5D版.mid` | Editable performance, intro and one cycle | `one.mid` |
| `make.py` | Composition, render and mix script | |
| `st.pkl` | Saved random states that `make.py` loads, so it writes the same notes | |
| `SOUNDFONT-LICENSE.txt` | Notice of the MuseScore_General soundfont | |

Both WAV files are 48 kHz, 16-bit stereo. All four audio files also carry an
embedded content-credentials (C2PA) record, which `make.py` does not write.
[SHA256SUMS.txt](SHA256SUMS.txt) lists the eight delivered files.

## Music

3/4 at 120 BPM, 88 bars, in C major. Piano opens, then clarinet (bar 17), flute
(33), vibraphone (49) and piano with flute (73) take the melody over guitar, bass
and strings. Percussion is 59 soft brush notes. The owner found the repeated
cymbals and hi-hat noisy, so this version has none.

The roadmap sketch says 96 BPM with a 16-bar loop. The chosen piece differs, and
the sketch is left as written.

## Rebuild

Run `make.py` in a copy of this folder: it reads `st.pkl` from the current
directory and writes its output there. It needs Python with mido, NumPy and
SciPy, plus FluidSynth, FFmpeg and `MuseScore_General_Full.sf3` at the path in
the script. The soundfont is not included, and the FluidSynth and soundfont
versions of the original render were not recorded.

The note-writing part was rerun on 2026-12-24 and reproduced the MIDI file
exactly. The audio was not rendered again.

## Checks and known limits

- **Loop point:** end to start is continuous. The high-frequency level at the
  join stays near the surrounding floor (-79 against -82 dBFS).
- **Intro into loop:** placing the two WAV files back to back leaves a jump of
  1,119 of 32,768 at the join, a likely click. The loop file begins with the
  ringing tail of its own last bar, which the intro does not lead into. The
  audition MP3 is one continuous render and does not contain this join. Fix it
  before the intro is used in the game.
- **Listening:** the audition holds two cycles. The three-cycle check in the
  [Audio Bible](../../AUDIO_BIBLE.md#loop-acceptance-and-evidence) is not recorded.
- **In the game:** not imported, played or balanced against sound effects.

## Licence

Rendered with MuseScore_General (MIT, with public-domain and CC0 parts). Its full
notice is in [SOUNDFONT-LICENSE.txt](SOUNDFONT-LICENSE.txt). It covers the
soundfont and sets no licence for this composition or recording.

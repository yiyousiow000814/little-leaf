# Native default music loops

Petal Promenade, Fiesta en Flor and Sunshine Skip retain their recording IDs, labels, editions and original MP3s. Desktop can select a separate score-length Ogg for each. If a derivative is missing or fails to load as Ogg, the original catalog recording still plays. Cloverlight's shipped loop, Automatic, Decorate, and the Web export definitions are unchanged.

## Native mixer evidence

Exact base: `838ab368f8d0aebb1c6128035b18b1207c2d456d`. Candidate Main SHA-256: `2b91ecd78b78484f41847baadbf21f1d83ac7001efcc9313bd971de62c3d3263`.

| Recording | Score boundary (frames at 44.1 kHz) | Original quiet at repeat | Desktop loop quiet at repeat |
| --- | ---: | ---: | ---: |
| Petal Promenade | 1,773,124 | 2,160 ms | 160 ms |
| Fiesta en Flor | 1,220,701 | 2,160 ms | 150 ms |
| Sunshine Skip | 2,052,153 | 2,230 ms | 230 ms |

Quiet means consecutive 10 ms windows below −60 dBFS around the repeat. The original comparison comes from the paired Linux laboratory mixer (203,264 stereo frames per arm). The desktop candidate's three results were also reproduced from a Linux Godot 4.6.3 native PCK mounted from a neutral directory, using the actual Main and its BGM bus (73,728 stereo frames per song, zero capture discards). Cold boot and two-process synthetic save reopening retained both the selected Petal recording and 431 fixture coins. The private QA pack is not a release artifact. These tests do not establish physical-device playback, Windows behavior or heavy-scene mid-track performance.

## Asset recovery

Match the original shipped MP3 by SHA-256 against the archived recording with the same name. Decode its archived lossless stereo master at 44.1 kHz to float32. Keep the first number of frames listed above, then sum the following 88,200 release-tail frames over the beginning at their original gain. Encode the result with FFmpeg `-fflags +bitexact -c:a libvorbis -q:a 7`. No notes, tempo or pitch change; the remaining quiet windows include musical rests. The three output files were byte-identical across two recovery runs. Each decoded stream was sample-identical to the corresponding independently qualified local pilot encoding before setting the bitexact container flag.

| Derived file | SHA-256 |
| --- | --- |
| Petal_R3_NativeLoop.ogg | `696bf4ade1eec47c95be6bc35d52a1f9a185973b15b7cf76533d75391ef7b75e` |
| Fiesta_R4_NativeLoop.ogg | `2abb035d0cd8571756666f4b8787bf5a308d3a9787701dbfe82005141e3065a5` |
| Sunshine_Skip_NativeLoop.ogg | `0ccba214e20f4fe2a1b43d6a715f43f2fb736f820d874fd31db47dac88ea202b` |

[Workflow diagram](default-native-music-loops.mmd) · [Comparison workbook](default-native-music-loops.xlsx)

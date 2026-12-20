# Daybook checkout

The guest rings the bell, withdraws their paw, then brings out the pouch.
The bell uses 40 ticks of lead-in. The uncompressed exchange takes 96 more
ticks at 60 Hz. Pouch contact follows its appearance by 57 ticks (0.95 s)
and the wallet settles once at tick 136. The clerk then turns a page and
writes two lines, each using a different part of a single pen recording.
One short swish follows both lines from clip tick 368. Its pitch and level
fall as the writing shrinks. One muted tap starts at tick 400 when the last
letter disappears in all four views. The lower and upper WAV slots hold
the swish and tap respectively.
These sounds follow the animation and use the existing SFX controls. The wallet
update is silent.

## Camera mix

At close range the page is down 4 dB, both pen strokes 5 dB and both ink
cues 3 dB relative to the SFX slider. Bell and pouch retain their trim.
The camera attenuates world sounds continuously from close focus (3×) to
silence at overview (1.45× or below). On displays with a smaller zoom
range, full gain is capped at the available maximum. Panning toward the
edge also fades existing voices. Missed one-shots do not replay on return.
The single eating loop follows the loudest eligible seated diner. Placement
uses the target, coin contacts use their landing points and checkout uses
the register. Menu clicks, intro prompts and music have no world position.

All four Freesound sources below are marked [CC0](https://creativecommons.org/publicdomain/zero/1.0/).
The game includes trimmed, filtered, level-adjusted mono WAVs at 32 kHz.

| Sound | Recording and author | Input file |
| --- | --- | --- |
| Bell | [Desk Bell by ChrisGrundlingh](https://freesound.org/people/ChrisGrundlingh/sounds/765637/) | [765637.ogg](https://cdn.freesound.org/previews/765/765637_15688696-hq.ogg) |
| Pouch | [Pouch of Gold Coins Place Down on Wood 02 by The_Frisbee_of_Peace](https://freesound.org/people/The_Frisbee_of_Peace/sounds/575582/) | [575582.mp3](https://cdn.freesound.org/previews/575/575582_6614920-hq.mp3) |
| Page | [Turning a page in a book by pierreluclandry](https://freesound.org/people/pierreluclandry/sounds/840192/) | [840192.mp3](https://cdn.freesound.org/previews/840/840192_14540612-hq.mp3) |
| Pen | [Fountainpen Write 1 Texture by hanasmusic](https://freesound.org/people/hanasmusic/sounds/841413/) | [841413.mp3](https://cdn.freesound.org/previews/841/841413_10563897-hq.mp3) |

Save the inputs outside the repo with the filenames above. From the repo root,
run `python tools/art/daybook_sfx.py <recordings-directory>` with FFmpeg on PATH.
The script checks the input SHA-256 hashes before writing any audio.

## Previous cash recording and placement history

The previous cash register used the exact supplied `SfxCash.mp3` selected by the user on 2026-10-14,
with no conversion or gain change. Placementv02 raises only the prior PCM24 candidate by4dB at the user's request. [SFX_DERIVATION.json](SFX_DERIVATION.json) records
both identities; original supplied files and previous candidate evidence remain
preserved separately.

| Event | Source | Gain | Duration |
| --- | --- | --- | --- |
| Previous cash settlement | `SfxCash.mp3` | unchanged | supplied MP3; measured decode 1.620 s |
| Successful placement | `SfxPlaceItem.mp3` | -9 dB cumulative (+4 dB from v01) | 0.418 s |

The existing successful-transaction hooks, SFX player, bus, voice limit and
enable/volume controls remain in place. UI clicks and music are unchanged.
The four voice slots have independent levels. Active world sounds track the camera.

The selected cash MP3 and placementv02 were imported and triggered by the actual
game fixture: all 11 functional checks passed. The user accepted the exact
placement +4 dB comparison on 2026-10-14. Both comparison windows use actual
game PCM at BGM70/SFX55 without additional gain or processing; no samples clip.
The accepted placement runtime SHA256 is
`c4efec5d7489b902e81e26669834fdec0de4f4f35101041699390dced2ef2098`.

The original comparison capture remains technically failed on 13 GL shader-cache
save errors in its long disposable Windows profile. The separate corrected
qualification passed 19 feedback and 12 ordinary native GL checks with no engine
diagnostics, observed mixer retirement and eight valid cache files in a short
isolated profile. It recorded no media and retains the original failed evidence.
The four other shutdown fixtures passed 32 floor, 22 stove, 48 worker and 18 staff
checks (120 total), with no engine diagnostics on exact current-main composition
`86f26acf` (base `2290efe`). Their functional assertions remain intact; each
teardown observed two mixer cycles within one second. Original canonical/source
qualification and final exact-head CI/Architecture review remain pending.

This focused evidence does not qualify whole-game performance or extended rapid
feedback overlap. Cooking/eating and their near-zoom behavior are preserved for
later work; level-up and watering await their future mechanics.

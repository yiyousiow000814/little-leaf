"""Prepare the CC0 recordings listed in game/assets/audio/sfx/README.md."""
import argparse
import hashlib
import subprocess
from pathlib import Path

OUTPUT = Path(__file__).resolve().parents[2] / "game/assets/audio/sfx"
SOURCES = {
    "765637.ogg": "ca7752508b3b64b644d28e9c292ddf240efbebdbe803a6c8b82fc79b9fe932af",
    "575582.mp3": "8c10495bb24fdef7df7677ba9e238fe4287fb89bcc26913e17982832fe7d0da6",
    "840192.mp3": "a63ccc0591dc799d428148c83c4602d61be2675a8c5400ca0f1f40daec03ee9b",
    "841413.mp3": "85ce4860a656a794043fd7ea3e4dbb35e1baec0b825b936612252c05c3f80eaf",
}
# Source, start, end, gain (dB), fade-out (s), filter. Keep the bell's natural decay
# under the handoff, and leave a breath between the two lines of handwriting.
CUTS = {
    "bell": ("765637.ogg", .412, 2.245, 6, .62, "highpass=f=260"),
    "purse": ("575582.mp3", .034, .550, 4, .09, "lowpass=f=6500"),
    "page": ("840192.mp3", .138, 1.048, 5, .12, "highpass=f=110"),
    "ink": ("841413.mp3", .16, 1.435, -5, .055, "lowpass=f=5400,atempo=1.20"),
    "flourish": ("841413.mp3", 2.206, 4.425, -5, .10, "lowpass=f=5400,atempo=1.15"),
}


def settle(ffmpeg, recordings, name, pitch, gain):
    """Draw a reversed page rustle into the soft resonance after the bell strike."""
    chain = (
        "[0:a]atrim=start=0.303:end=0.503,asetpts=PTS-STARTPTS,areverse,"
        "highpass=f=450,lowpass=f=4100,afade=t=in:d=0.165,afade=t=out:st=0.167:d=0.033[paper];"
        "[1:a]atrim=start=0.52:end=1.39,asetpts=PTS-STARTPTS,aresample=32000,"
        f"asetrate={round(32000*pitch)},aresample=32000,atrim=end=0.68,"
        "afade=t=in:d=0.035,afade=t=out:st=0.13:d=0.55:curve=tri,adelay=165:all=1[ring];"
        f"[paper][ring]amix=inputs=2:weights='1.4 0.87':normalize=0,volume={gain}dB"
    )
    subprocess.run([ffmpeg, "-nostdin", "-v", "error", "-y",
                    "-i", str(recordings / "840192.mp3"), "-i", str(recordings / "765637.ogg"),
                    "-filter_complex", chain, "-ar", "32000", "-ac", "1", "-c:a", "pcm_s16le",
                    str(OUTPUT / f"daybook_{name}.wav")], check=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("recordings", type=Path)
    parser.add_argument("--ffmpeg", default="ffmpeg")
    args = parser.parse_args()
    for path, expected in SOURCES.items():
        if hashlib.sha256((args.recordings / path).read_bytes()).hexdigest() != expected:
            raise ValueError(f"Unexpected recording: {path}")
    for name, (src, start, end, gain, tail, filters) in CUTS.items():
        chain = (f"atrim=start={start}:end={end},asetpts=PTS-STARTPTS,"
                 f"aformat=channel_layouts=mono,{filters},volume={gain}dB,"
                 f"afade=t=in:d=0.004,areverse,afade=t=in:d={tail},areverse")
        subprocess.run([args.ffmpeg, "-nostdin", "-v", "error", "-y",
                        "-i", str(args.recordings / src), "-af", chain,
                        "-ar", "32000", "-c:a", "pcm_s16le",
                        str(OUTPUT / f"daybook_{name}.wav")], check=True)
    settle(args.ffmpeg, args.recordings, "lower", .63, 0)
    settle(args.ffmpeg, args.recordings, "upper", .945, 2)


if __name__ == "__main__":
    main()

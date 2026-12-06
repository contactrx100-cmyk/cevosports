#!/usr/bin/env python3
"""Assemble the 25-second "Pace" triathlon short.

Inputs (relative to this folder):
  clips/01.mp4 .. clips/05.mp4   video clips, any size (cropped to 9:16)
  vo/01.mp3 .. vo/05.mp3         voiceover line for each scene (optional; silence if missing)
  music.mp3                      optional background track, mixed low
Output: out/pace_25s.mp4 (1080x1920, 30 fps)

Captions are shown one word at a time, spread evenly over each voiceover line.
Run with --placeholder to test the pipeline with generated colour clips.
"""
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
W, H, FPS, SCENE = 1080, 1920, 30, 5.0
FONT = "Inter Display"

SCENES = [
    {"text": "I thought harder was always better.", "stat": "PB", "color": "&H0060FF6E"},
    {"text": "So I went all in... and blew up.", "stat": "DNF", "color": "&H004040FF"},
    {"text": "Eighty percent easy. Patience wins races.", "stat": None, "color": None},
    {"text": "Nobody claps for the boring days.", "stat": None, "color": None},
    {"text": "But that's where races are won.", "stat": "1ST", "color": "&H0060FF6E"},
]
HIGHLIGHT = {"greedy", "blew", "patience", "boring", "won."}


def run(cmd):
    subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)


def duration(path):
    out = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", path],
        check=True, capture_output=True, text=True).stdout.strip()
    return float(out)


def ts(t):
    h, rem = divmod(t, 3600)
    m, s = divmod(rem, 60)
    return f"{int(h)}:{int(m):02d}:{s:05.2f}"


def ass_for_scene(scene, vo_len, path):
    head = f"""[Script Info]
ScriptType: v4.00+
PlayResX: {W}
PlayResY: {H}

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Word,{FONT},118,&H00FFFFFF,&H00FFFFFF,&H00000000,&H64000000,-1,0,0,0,100,100,2,0,1,7,4,5,40,40,0,1
Style: Stat,{FONT},230,&H0060FF6E,&H00FFFFFF,&H00000000,&H64000000,-1,0,0,0,100,100,4,0,1,9,0,8,40,40,170,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    lines = []
    if scene["stat"]:
        pop = r"{\fscx60\fscy60\t(0,180,\fscx100\fscy100)\c" + scene["color"] + r"\3c&H00000000&\blur2}"
        lines.append(f"Dialogue: 1,{ts(0.15)},{ts(SCENE - 0.1)},Stat,,0,0,0,,{pop}{scene['stat']}")
    words = scene["text"].split()
    start, span = 0.25, max(vo_len, 1.5) - 0.1
    step = span / len(words)
    for i, word in enumerate(words):
        a, b = start + i * step, min(start + (i + 1) * step, SCENE - 0.05)
        tag = r"{\fscx85\fscy85\t(0,90,\fscx100\fscy100)"
        tag += r"\c&H0060FF6E&}" if word.lower().strip(".,") in {h.strip(".") for h in HIGHLIGHT} else "}"
        lines.append(f"Dialogue: 0,{ts(a)},{ts(b)},Word,,0,0,0,,{tag}{word.upper()}")
    with open(path, "w") as f:
        f.write(head + "\n".join(lines) + "\n")


def make_placeholders():
    os.makedirs(os.path.join(HERE, "clips"), exist_ok=True)
    colors = ["0x1b2a49", "0x4a1f1f", "0x24333b", "0x1f3d2b", "0x3b3317"]
    for i, c in enumerate(colors, 1):
        run(["ffmpeg", "-y", "-f", "lavfi", "-i", f"color=c={c}:s=720x1280:d={SCENE}:r={FPS}",
             "-vf", f"drawtext=font='{FONT}':text='CLIP {i:02d}':fontsize=60:fontcolor=white@0.3:x=(w-tw)/2:y=h*0.8",
             "-pix_fmt", "yuv420p", os.path.join(HERE, "clips", f"{i:02d}.mp4")])


def main():
    if "--placeholder" in sys.argv:
        make_placeholders()
    tmp = os.path.join(HERE, "build")
    out_dir = os.path.join(HERE, "out")
    os.makedirs(tmp, exist_ok=True)
    os.makedirs(out_dir, exist_ok=True)
    parts = []
    for i, scene in enumerate(SCENES, 1):
        clip = os.path.join(HERE, "clips", f"{i:02d}.mp4")
        vo = os.path.join(HERE, "vo", f"{i:02d}.mp3")
        has_vo = os.path.exists(vo)
        vo_len = min(duration(vo), SCENE - 0.3) if has_vo else 3.5
        ass = os.path.join(tmp, f"{i:02d}.ass")
        ass_for_scene(scene, vo_len, ass)
        part = os.path.join(tmp, f"{i:02d}.mp4")
        vf = (f"scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},fps={FPS},"
              f"trim=duration={SCENE},setpts=PTS-STARTPTS,ass={ass},format=yuv420p")
        audio_in = ["-i", vo] if has_vo else ["-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo"]
        run(["ffmpeg", "-y", "-stream_loop", "-1", "-i", clip, *audio_in,
             "-filter_complex", f"[0:v]{vf}[v];[1:a]aresample=48000,aformat=channel_layouts=stereo,"
             f"apad,atrim=duration={SCENE}[a]",
             "-map", "[v]", "-map", "[a]", "-t", str(SCENE),
             "-c:v", "libx264", "-preset", "medium", "-crf", "19", "-c:a", "aac", "-b:a", "192k", part])
        parts.append(part)

    end = os.path.join(tmp, "end.mp4")
    run(["ffmpeg", "-y", "-f", "lavfi", "-i", f"color=c=0x0b1418:s={W}x{H}:d=2.5:r={FPS}",
         "-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo",
         "-vf", (f"drawtext=font='Inter Display Black':text='CEVO SPORTS':fontsize=130:fontcolor=0x2ee6c8:"
                 f"x=(w-tw)/2:y=(h-th)/2-60:alpha='min(1,t/0.4)',"
                 f"drawtext=font='{FONT}':text='Train smart. Race strong.':fontsize=58:fontcolor=white:"
                 f"x=(w-tw)/2:y=(h/2)+70:alpha='min(1,max(0,(t-0.4)/0.4))',format=yuv420p"),
         "-t", "2.5", "-c:v", "libx264", "-crf", "19", "-c:a", "aac", end])
    parts.append(end)

    listfile = os.path.join(tmp, "list.txt")
    with open(listfile, "w") as f:
        f.writelines(f"file '{p}'\n" for p in parts)
    joined = os.path.join(tmp, "joined.mp4")
    run(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", listfile, "-c", "copy", joined])

    final = os.path.join(out_dir, "pace_25s.mp4")
    music = os.path.join(HERE, "music.mp3")
    if os.path.exists(music):
        run(["ffmpeg", "-y", "-i", joined, "-i", music, "-filter_complex",
             "[1:a]volume=0.18,afade=t=out:st=25:d=2.5[m];[0:a][m]amix=inputs=2:duration=first:normalize=0[a]",
             "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", final])
    else:
        os.replace(joined, final)
    print(final, f"{duration(final):.1f}s")


if __name__ == "__main__":
    main()

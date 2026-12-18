#!/usr/bin/env python3
"""Assemble one Toon Episodes part from stills, clips and a voice-over.

Usage: python3 edit_part.py spec.json

The spec (JSON) looks like this:
{
  "workdir": "/path/to/part",            # images/clips are looked up here, output goes to workdir/out
  "tag": "",                              # optional small label top left; leave out (videos show no part number)
  "tts_python": "/path/to/venv/bin/python",
  "tts_model_dir": "/path/to/kokoro",     # holds kokoro-v1.0.onnx and voices-v1.0.bin
  "voice": "am_michael", "speed": 0.95,
  "pause": 0.8,                           # silence after each voice-over line
  "segments": [
    {"vo": "Line of narration.",
     "tail": 0.0,                         # optional extra seconds after the pause
     "voice": "bf_emma",                  # optional: another voice for this line
     "shots": [{"file": "s01.mp4", "move": "in", "overlay": "Text", "color": "amber"}]}
  ],
  "split_after": 5,                       # YouTube Short A = segments 1..5, Short B = the rest
  "short_b_label": "",                    # optional label at the start of Short B; leave out
  "endcard": {"logo": "/path/logo.png", "lines": ["Part 2 tomorrow", "Follow for more"], "duration": 2.5}
}
A shot whose file ends in .mp4 is a video clip (its sound is kept quietly as atmosphere; a clip up to
20 % shorter than its shot is slowed down to fit, so make clips as long as their voice-over line);
anything else is a still that gets a slow camera move ("in", "out", "up", "down", "left", "right").
"""
import json, os, subprocess, sys, wave

W, H, FPS = 1080, 1920, 30
FONT_BLACK = "/usr/share/fonts/opentype/inter/InterDisplay-Black.otf"
FONT_BOLD = "/usr/share/fonts/opentype/inter/InterDisplay-Bold.otf"
AMBER, WHITE = "0xFFD23F", "0xFFFFFF"
TTS = r'''
import sys, soundfile as sf
from kokoro_onnx import Kokoro
m, voice, speed, text, out = sys.argv[1], sys.argv[2], float(sys.argv[3]), sys.argv[4], sys.argv[5]
k = Kokoro(m + "/kokoro-v1.0.onnx", m + "/voices-v1.0.bin")
s, sr = k.create(text, voice=voice, speed=speed, lang="en-us")
sf.write(out, s, sr)
'''


def run(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0:
        sys.exit("ffmpeg failed:\n" + " ".join(cmd) + "\n" + r.stderr[-3000:])


def wav_len(path):
    with wave.open(path) as w:
        return w.getnframes() / w.getframerate()


def media_seconds(path):
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", path],
                       capture_output=True, text=True)
    try:
        return float(r.stdout.strip())
    except ValueError:
        return 0.0


def has_audio(path):
    r = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "a", "-show_entries",
                        "stream=index", "-of", "csv=p=0", path], capture_output=True, text=True)
    return bool(r.stdout.strip())


def textfile(tmp, name, text):
    p = os.path.join(tmp, name)
    with open(p, "w") as f:
        f.write(text)
    return p


def drawtext(tf, font, size, color, x, y, border=6, extra=""):
    return (f"drawtext=fontfile={font}:textfile={tf}:fontsize={size}:fontcolor={color}:"
            f"borderw={border}:bordercolor=0x0B0A14:x={x}:y={y}{extra}")


def caption_chunks(text, max_words=3, max_chars=16):
    """Split a voice-over line into short caption chunks (viral-style subtitles)."""
    words = text.replace("...", "…").replace('"', "").split()
    chunks, cur = [], []
    for w in words:
        if cur and (len(cur) >= max_words or len(" ".join(cur + [w])) > max_chars):
            chunks.append(" ".join(cur))
            cur = []
        cur.append(w)
        if w.endswith((".", "?", "!", ",", "…")):
            chunks.append(" ".join(cur))
            cur = []
    if cur:
        chunks.append(" ".join(cur))
    return chunks


def ken_burns(move, frames):
    n = max(frames - 1, 1)
    if move == "out":
        z, x, y = f"1.14-0.14*on/{n}", "iw/2-(iw/zoom/2)", "ih/2-(ih/zoom/2)"
    elif move in ("up", "down"):
        z = "1.12"
        y = f"(ih-ih/zoom)*(on/{n})" if move == "down" else f"(ih-ih/zoom)*(1-on/{n})"
        x = "iw/2-(iw/zoom/2)"
    elif move in ("left", "right"):
        z = "1.12"
        x = f"(iw-iw/zoom)*(on/{n})" if move == "right" else f"(iw-iw/zoom)*(1-on/{n})"
        y = "ih/2-(ih/zoom/2)"
    else:  # "in"
        z, x, y = f"1+0.14*on/{n}", "iw/2-(iw/zoom/2)", "ih/2-(ih/zoom/2)"
    return f"zoompan=z='{z}':x='{x}':y='{y}':d={frames}:s={W}x{H}:fps={FPS}"


def render_shot(spec, shot, dur, idx, tmp, tagfile):
    src = os.path.join(spec["workdir"], shot["file"])
    frames = round(dur * FPS)
    out_v, out_a = os.path.join(tmp, f"v{idx:03d}.mp4"), os.path.join(tmp, f"a{idx:03d}.wav")
    overlays = [drawtext(tagfile, FONT_BOLD, 40, WHITE + "@0.85", "60", "120", 4)] if tagfile else []
    if shot.get("overlay"):
        tf = textfile(tmp, f"o{idx:03d}.txt", shot["overlay"])
        col = AMBER if shot.get("color") == "amber" else WHITE
        start = shot.get("overlay_from", 0.3)
        oy = "h*0.17" if spec.get("captions") else "h*0.70"
        overlays.append(drawtext(tf, FONT_BLACK, 76, col, "(w-text_w)/2", oy, 7,
                                 f":enable='gte(t,{start})'"))
    post = ",".join(overlays) or "null"
    if src.endswith(".mp4"):
        # A clip a little shorter than its shot is slowed down (up to 20 %) instead of
        # ending on a frozen frame; only what is still missing after that is frozen.
        clip_len = media_seconds(src)
        slow = min(dur / clip_len, 1.2) if 0 < clip_len < dur else 1.0
        speed = f"setpts={slow:.4f}*PTS," if slow > 1.0 else ""
        vf = (f"{speed}scale={W}:{H}:force_original_aspect_ratio=increase:flags=lanczos,crop={W}:{H},setsar=1,fps={FPS},"
              f"tpad=stop_mode=clone:stop_duration={dur},trim=duration={dur},{post},format=yuv420p")
        run(["ffmpeg", "-y", "-loglevel", "error", "-i", src, "-vf", vf, "-an", "-r", str(FPS),
             "-c:v", "libx264", "-preset", "veryfast", "-crf", "19", out_v])
        if has_audio(src):
            run(["ffmpeg", "-y", "-loglevel", "error", "-i", src, "-af",
                 f"aresample=48000,pan=stereo|c0=c0|c1=c0,apad=whole_dur={dur},atrim=duration={dur},"
                 f"afade=t=out:st={max(dur-0.4,0)}:d=0.4", "-ar", "48000", out_a])
        else:
            run(["ffmpeg", "-y", "-loglevel", "error", "-f", "lavfi", "-i",
                 "anullsrc=r=48000:cl=stereo", "-t", str(dur), out_a])
    else:
        vf = (f"scale={W*2}:{H*2}:force_original_aspect_ratio=increase:flags=lanczos,crop={W*2}:{H*2},"
              f"{ken_burns(shot.get('move', 'in'), frames)},setsar=1,{post},format=yuv420p")
        run(["ffmpeg", "-y", "-loglevel", "error", "-loop", "1", "-i", src, "-vf", vf,
             "-frames:v", str(frames), "-r", str(FPS), "-c:v", "libx264", "-preset", "veryfast",
             "-crf", "19", out_v])
        run(["ffmpeg", "-y", "-loglevel", "error", "-f", "lavfi", "-i",
             "anullsrc=r=48000:cl=stereo", "-t", str(dur), out_a])
    return out_v, out_a


def render_endcard(spec, tmp, tagfile):
    ec = spec["endcard"]
    dur = ec.get("duration", 2.5)
    out_v, out_a = os.path.join(tmp, "v999.mp4"), os.path.join(tmp, "a999.wav")
    y = 1200
    filt = (f"color=c=0x140B33:s={W}x{H}:d={dur}:r={FPS}[base];"
            f"movie={ec['logo']},scale=520:520,format=rgba,"
            "geq=r='r(X,Y)':g='g(X,Y)':b='b(X,Y)':a='255*clip((W/2-2-hypot(X-W/2,Y-H/2))/3,0,1)'[logo];"
            "[base][logo]overlay=(W-w)/2:520")
    for i, line in enumerate(ec["lines"]):
        tf = textfile(tmp, f"e{i}.txt", line)
        col, size = (AMBER, 84) if i == 0 else (WHITE, 58)
        filt += "," + drawtext(tf, FONT_BLACK, size, col, "(w-text_w)/2", str(y), 7)
        y += 120
    filt += ",format=yuv420p"
    run(["ffmpeg", "-y", "-loglevel", "error", "-f", "lavfi", "-i", filt, "-t", str(dur),
         "-r", str(FPS), "-c:v", "libx264", "-preset", "veryfast", "-crf", "19", out_v])
    run(["ffmpeg", "-y", "-loglevel", "error", "-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo",
         "-t", str(dur), out_a])
    return out_v, out_a, dur


def concat(files, out, tmp, name):
    lst = textfile(tmp, name, "".join(f"file '{f}'\n" for f in files))
    run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", out])


def main():
    spec = json.load(open(sys.argv[1]))
    # The user asked on 2026-12-17 for videos with no on-screen text at all (voice-over only):
    # captions, overlays, tag and end-card lines are dropped unless the spec sets "text": true.
    if not spec.get("text", False):
        spec["captions"] = False
        spec["tag"] = ""
        for seg in spec["segments"]:
            for shot in seg.get("shots", []):
                shot.pop("overlay", None)
        if spec.get("endcard"):
            spec["endcard"]["lines"] = []
    wd = spec["workdir"]
    tmp, out = os.path.join(wd, "tmp"), os.path.join(wd, "out")
    os.makedirs(tmp, exist_ok=True)
    os.makedirs(out, exist_ok=True)
    tagfile = textfile(tmp, "tag.txt", spec["tag"]) if spec.get("tag") else None
    pause = spec.get("pause", 0.8)
    lead = 0.25

    vids, ambs, vo_parts, seg_ends, t = [], [], [], [], 0.0
    caps = []
    idx = 0
    for si, seg in enumerate(spec["segments"]):
        vo = os.path.join(tmp, f"vo{si:02d}.wav")
        # the cache is keyed by line, voice and speed, so an edited line is spoken again
        key = "\n".join([seg["vo"], seg.get("voice", spec.get("voice", "am_michael")),
                         str(seg.get("speed", spec.get("speed", 0.95)))])
        keyfile = vo + ".key"
        if os.path.exists(vo) and (not os.path.exists(keyfile) or open(keyfile).read() != key):
            os.remove(vo)
        if not os.path.exists(vo):
            r = subprocess.run([spec["tts_python"], "-I", "-c", TTS, spec["tts_model_dir"],
                                seg.get("voice", spec.get("voice", "am_michael")),
                                str(seg.get("speed", spec.get("speed", 0.95))),
                                seg["vo"], vo], capture_output=True, text=True)
            if r.returncode != 0:
                sys.exit("TTS failed: " + r.stderr[-2000:])
            with open(keyfile, "w") as f:
                f.write(key)
        dur = lead + wav_len(vo) + pause + seg.get("tail", 0.0)
        # voice-over track for this segment: lead silence + line, padded to the segment length
        padded = os.path.join(tmp, f"vop{si:02d}.wav")
        run(["ffmpeg", "-y", "-loglevel", "error", "-i", vo, "-af",
             f"aresample=48000,pan=stereo|c0=c0|c1=c0,adelay={int(lead*1000)}|{int(lead*1000)},"
             f"apad=whole_dur={dur},atrim=duration={dur}", "-ar", "48000", padded])
        vo_parts.append(padded)
        if spec.get("captions"):
            chunks = caption_chunks(seg.get("caption", seg["vo"]))
            vl = wav_len(vo)
            total = sum(len(c) + 3 for c in chunks)
            c0 = t + lead
            for c in chunks:
                cd = vl * (len(c) + 3) / total
                caps.append((c0, c0 + cd, c, seg.get("voice") not in (None, spec.get("voice"))))
                c0 += cd
        shots = seg["shots"]
        weights = [s.get("weight", 1.0) for s in shots]
        for shot, wgt in zip(shots, weights):
            sd = dur * wgt / sum(weights)
            v, a = render_shot(spec, shot, sd, idx, tmp, tagfile)
            vids.append(v)
            ambs.append(a)
            idx += 1
        t += dur
        seg_ends.append(t)

    if spec.get("endcard"):
        v, a, d = render_endcard(spec, tmp, tagfile)
        vids.append(v)
        ambs.append(a)
        sil = os.path.join(tmp, "vop99.wav")
        run(["ffmpeg", "-y", "-loglevel", "error", "-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo",
             "-t", str(d), sil])
        vo_parts.append(sil)
        t += d

    video = os.path.join(tmp, "video.mp4")
    amb = os.path.join(tmp, "amb.wav")
    votrack = os.path.join(tmp, "vo.wav")
    concat(vids, video, tmp, "v.txt")
    concat(ambs, amb, tmp, "a.txt")
    concat(vo_parts, votrack, tmp, "o.txt")

    if caps or spec.get("grade"):
        vf = []
        if spec.get("grade"):
            vf.append("eq=contrast=1.06:saturation=1.10,unsharp=5:5:0.7:5:5:0.0,"
                      "vignette=angle=PI/5")
        for i, (a, b, c, other) in enumerate(caps):
            tf = textfile(tmp, f"cap{i:03d}.txt", c.upper())
            col = AMBER if other else WHITE
            vf.append(drawtext(tf, FONT_BLACK, 70, col, "(w-text_w)/2", "h*0.74", 9,
                               f":enable='between(t,{a:.3f},{b:.3f})'"))
        graded = os.path.join(tmp, "video_final.mp4")
        script = textfile(tmp, "final_vf.txt", ",".join(vf))
        run(["ffmpeg", "-y", "-loglevel", "error", "-i", video, "-filter_script:v", script,
             "-c:v", "libx264", "-preset", "medium", "-crf", "19", "-maxrate", "9M", "-bufsize", "18M",
             "-pix_fmt", "yuv420p", graded])
        video = graded

    music = spec.get("music")
    if music and not os.path.isabs(music):
        music = os.path.join(wd, music)  # relative music paths live in the workdir
    full = os.path.join(out, "full.mp4")
    if music:
        run(["ffmpeg", "-y", "-loglevel", "error", "-stream_loop", "-1", "-i", music, "-t", str(t),
             "-af", f"aresample=48000,volume={spec.get('music_volume', 0.12)},"
             f"afade=t=in:d=1.5,afade=t=out:st={max(t-2.5,0):.2f}:d=2.5", "-ac", "2",
             os.path.join(tmp, "music.wav")])
    run(["ffmpeg", "-y", "-loglevel", "error", "-i", video, "-i", votrack, "-i", amb,
         "-f", "lavfi", "-t", str(t), "-i", "anoisesrc=c=brown:r=48000:a=0.5",
         *(["-i", os.path.join(tmp, "music.wav")] if music else []),
         "-filter_complex",
         "[1:a]volume=1.0[v];[2:a]volume=0.30[m];[3:a]lowpass=f=180,volume=0.06,"
         "pan=stereo|c0=c0|c1=c0[d];" + ("[v][m][d][4:a]amix=inputs=4:normalize=0," if music else
                                       "[v][m][d]amix=inputs=3:normalize=0,") +
         "alimiter=limit=0.95,loudnorm=I=-14:TP=-1.5:LRA=11[a]",
         "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
         "-ar", "48000", "-movflags", "+faststart", full])

    # Voice-only copy for TikTok reminder posts: the user adds a TikTok sound in the app.
    voice_only = None
    # TikTok cover (user's wish 2026-12-18): "cover": {"title": "Floor 4", "part": 2, "image": "s01.png"}
    # writes out/cover.jpg ("PART N" on a picture of the part). The voice-only TikTok video gets this
    # cover as its last 0.5 s, so the user can pick it as the cover in the TikTok app.
    cover = None
    if spec.get("cover"):
        c = spec["cover"]
        src = c.get("image", "s01.png")
        src = src if os.path.isabs(src) else os.path.join(wd, src)
        cover = os.path.join(out, "cover.jpg")
        run([sys.executable, os.path.join(os.path.dirname(os.path.abspath(__file__)), "make_cover.py"),
             src, cover, "--title", str(c["title"]), "--part", str(c["part"]), "--at", str(c.get("at", 3.0))])
    if spec.get("voice_only_version"):
        voice_only = os.path.join(out, "voice_only.mp4")
        if cover:
            run(["ffmpeg", "-y", "-loglevel", "error", "-i", video, "-i", votrack,
                 "-loop", "1", "-framerate", str(FPS), "-t", "0.5", "-i", cover,
                 "-f", "lavfi", "-t", "0.5", "-i", "anullsrc=r=48000:cl=stereo",
                 "-filter_complex",
                 f"[2:v]scale={W}:{H},setsar=1,format=yuv420p,fps={FPS}[cv];[0:v]setsar=1,format=yuv420p[mv];"
                 "[1:a]aresample=48000,aformat=channel_layouts=stereo[va];"
                 "[mv][va][cv][3:a]concat=n=2:v=1:a=1[v][a0];"
                 "[a0]alimiter=limit=0.95,loudnorm=I=-14:TP=-1.5:LRA=11[a]",
                 "-map", "[v]", "-map", "[a]", "-c:v", "libx264", "-preset", "medium", "-crf", "19",
                 "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k",
                 "-ar", "48000", "-movflags", "+faststart", voice_only])
        else:
            run(["ffmpeg", "-y", "-loglevel", "error", "-i", video, "-i", votrack,
                 "-filter_complex", "[1:a]alimiter=limit=0.95,loudnorm=I=-14:TP=-1.5:LRA=11[a]",
                 "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
                 "-ar", "48000", "-movflags", "+faststart", voice_only])

    if not spec.get("split_after"):
        print(json.dumps({"full": full, "voice_only": voice_only, "cover": cover, "full_seconds": round(t, 2)}))
        return
    split = seg_ends[spec["split_after"] - 1]
    a_out = os.path.join(out, "short_a.mp4")
    b_out = os.path.join(out, "short_b.mp4")
    run(["ffmpeg", "-y", "-loglevel", "error", "-i", full, "-t", f"{split:.3f}",
         "-af", f"afade=t=out:st={split-0.3:.3f}:d=0.3",
         "-c:v", "libx264", "-preset", "veryfast", "-crf", "19", "-c:a", "aac", "-b:a", "192k",
         "-movflags", "+faststart", a_out])
    vf = []
    if spec.get("short_b_label"):
        lab = textfile(tmp, "blabel.txt", spec["short_b_label"])
        vf = ["-vf", drawtext(lab, FONT_BLACK, 64, AMBER, "(w-text_w)/2", "h*0.16", 7,
                              ":enable='lt(t,2.2)'")]
    run(["ffmpeg", "-y", "-loglevel", "error", "-ss", f"{split:.3f}", "-i", full, *vf,
         "-af", "afade=t=in:st=0:d=0.2",
         "-c:v", "libx264", "-preset", "veryfast", "-crf", "19", "-c:a", "aac", "-b:a", "192k",
         "-movflags", "+faststart", b_out])
    print(json.dumps({"full": full, "full_seconds": round(t, 2), "short_a": a_out,
                      "short_a_seconds": round(split, 2), "short_b": b_out,
                      "short_b_seconds": round(t - split, 2)}))


if __name__ == "__main__":
    main()

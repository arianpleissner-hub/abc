#!/usr/bin/env python3
"""Make a TikTok cover (thumbnail) for one part: a picture from the part with "PART N" on it.

Usage: python3 make_cover.py <image or video> <out.jpg> --title "FLOOR 4" --part 2 [--at 3.0]

The user asked on 2026-12-18 for TikTok covers that show the part number. The text stays inside the
middle 3:4 area, because TikTok's profile grid crops covers to 3:4. The video itself keeps no text.
"""
import argparse, os, subprocess, tempfile
from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H = 1080, 1920
FONT = "/usr/share/fonts/opentype/inter/InterDisplay-Black.otf"
YELLOW, WHITE = (255, 210, 63), (255, 255, 255)


def load(src, at):
    if src.lower().endswith((".mp4", ".mov")) or src.startswith("http"):
        tmp = tempfile.NamedTemporaryFile(suffix=".png", delete=False).name
        subprocess.run(["ffmpeg", "-nostdin", "-loglevel", "error", "-y", "-ss", str(at), "-i", src,
                        "-frames:v", "1", tmp], check=True)
        src = tmp
    im = Image.open(src).convert("RGB")
    # cover-crop to 9:16
    r = max(W / im.width, H / im.height)
    im = im.resize((round(im.width * r), round(im.height * r)), Image.LANCZOS)
    x, y = (im.width - W) // 2, (im.height - H) // 2
    return im.crop((x, y, x + W, y + H))


def text(draw, xy, s, size, fill, stroke):
    f = ImageFont.truetype(FONT, size)
    w = draw.textlength(s, font=f)
    draw.text((xy[0] - w / 2, xy[1]), s, font=f, fill=fill, stroke_width=stroke, stroke_fill=(0, 0, 0))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("src"); ap.add_argument("out")
    ap.add_argument("--title", required=True); ap.add_argument("--part", required=True)
    ap.add_argument("--at", type=float, default=3.0)
    a = ap.parse_args()
    im = load(a.src, a.at)
    # dark gradient over the lower half so the text reads on any picture
    shade = Image.new("L", (1, H))
    for yy in range(H):
        t = max(0.0, (yy - H * 0.45) / (H * 0.4))
        shade.putpixel((0, yy), int(205 * min(t, 1.0)))
    black = Image.new("RGB", (W, H), (0, 0, 0))
    im = Image.composite(black, im, shade.resize((W, H)))
    d = ImageDraw.Draw(im)
    part = a.part if not a.part.isdigit() else f"PART {a.part}"
    text(d, (W / 2, H * 0.635), a.title.upper(), 92, WHITE, 6)
    text(d, (W / 2, H * 0.695), part.upper(), 190, YELLOW, 10)
    os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
    im.save(a.out, quality=92)


if __name__ == "__main__":
    main()

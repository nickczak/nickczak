#!/usr/bin/env python3
"""Generate an offline browser animation and a seamless README WebP.

Install Pillow, then run: python3 generate.py
Outputs are written alongside this script. No network requests are needed.
"""
import argparse
import json
import math
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

TOOLS = [
    ('C++', '#00599C'), ('Java', '#ED8B00'), ('Python', '#3776AB'),
    ('SQL', '#336791'), ('TypeScript', '#3178C6'), ('JavaScript', '#B59B00'),
    ('Spring Boot', '#50852C'), ('PostgreSQL', '#4169E1'), ('SQLite', '#00758F'),
    ('DynamoDB', '#4053D6'), ('Angular', '#DD0031'), ('React', '#087E9B'),
    ('AWS Lambda', '#BD6900'), ('API Gateway', '#B76A00'), ('Cognito', '#DD344C'),
    ('AWS SAM', '#BD6900'), ('Docker', '#2496ED'), ('GitHub Actions', '#2088FF'),
    ('Linux', '#7D6900'), ('Git', '#F05032'), ('CMake', '#064F8C'),
    ('Valgrind', '#6B3FA0'), ('Catch2', '#43802A'), ('pytest', '#0A9EDC'),
    ('JUnit', '#25A162'),
]
ROOT = Path(__file__).resolve().parent
W, H = 1000, 340


def brightness(depth):
    back = max(0, -depth)
    fade = back * back * (3 - 2 * back)
    return 1 - .38 * fade


def position(index, angle):
    # Three circular tracks; each badge traverses the full front/back orbit.
    track = index % 3
    row = index // 3
    count = len(TOOLS[track::3])
    theta = angle + row * math.tau / count + track * .38
    depth = math.sin(theta)
    scale = .67 + .32 * (depth + 1) / 2
    return W / 2 + 370 * math.cos(theta), H / 2 + (track - 1) * 75 + 40 * depth, depth, scale


def font(size):
    try:
        return ImageFont.truetype('DejaVuSans.ttf', size)
    except OSError:
        return ImageFont.load_default(size=size)


def render(angle):
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    items = [(position(i, angle), name, color) for i, (name, color) in enumerate(TOOLS)]
    for (x, y, depth, scale), name, color in sorted(items, key=lambda item: item[0][2]):
        f = font(round(20 * scale))
        width = d.textlength(name, font=f) + 44 * scale
        height = 44 * scale
        light = brightness(depth)
        rgb = tuple(round(int(color[j:j + 2], 16) * light) for j in (1, 3, 5))
        fg = (round(255 * light),) * 3
        box = (x - width / 2, y - height / 2, x + width / 2, y + height / 2)
        d.rounded_rectangle(box, radius=round(7 * scale), fill=rgb)
        d.text((x, y), name, font=f, fill=fg, anchor='mm')
    return im


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--seconds', type=float, default=16)
    parser.add_argument('--fps', type=int, default=50)
    args = parser.parse_args()
    if args.seconds <= 0 or not 1 <= args.fps <= 50:
        parser.error('seconds must be positive; fps must be between 1 and 50')
    html = (ROOT / 'template.html').read_text()
    (ROOT / 'preview.html').write_text(html.replace('__TOOLS__', json.dumps(TOOLS)).replace('__SECONDS__', str(args.seconds)))
    count = max(2, round(args.seconds * args.fps))
    frames = [
        render(math.tau * i / count).resize((800, 272), Image.Resampling.LANCZOS)
        for i in range(count)
    ]
    duration_ms = args.seconds * 1000
    durations = [
        round((i + 1) * duration_ms / count) - round(i * duration_ms / count)
        for i in range(count)
    ]
    frames[0].save(
        ROOT / 'tools-orbit.webp',
        save_all=True,
        append_images=frames[1:],
        duration=durations,
        loop=0,
        lossless=True,
    )
    render(.8).save(ROOT / 'poster.png')
    print(f'Created preview.html, tools-orbit.webp ({count} frames), and poster.png')


if __name__ == '__main__':
    main()

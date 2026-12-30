#!/usr/bin/env python3
"""Make the web copies of the explainer frames.

The frames are the AI-generated photographs of one fictional man that the feature-series
explainers (src/components/Explainer.astro) crossfade between: one picture per rule, the man on
the left third, dark empty space on the right where the words go. The originals are kept outside
the repo (they are big); this writes two WebP sizes of each into public/explain/:

    <name>-1280.webp   1280 x 720, for the figure on a laptop
    <name>-768.webp     768 x 432, for phones

Usage:  python3 tools/frames.py <folder with the original PNGs> [name ...]
With no names, every PNG in the folder is converted; a frame that already has both sizes is skipped
unless the original is newer.
"""
import sys
from pathlib import Path

from PIL import Image

OUT = Path(__file__).resolve().parent.parent / 'public' / 'explain'
SIZES = ((1280, 720), (768, 432))
QUALITY = 80


def convert(src: Path) -> list[Path]:
    made = []
    with Image.open(src) as im:
        im = im.convert('RGB')
        # Centre-crop to 16:9 first, so every size has the same framing.
        w, h = im.size
        if w * 9 != h * 16:
            if w * 9 > h * 16:
                nw = h * 16 // 9
                im = im.crop(((w - nw) // 2, 0, (w - nw) // 2 + nw, h))
            else:
                nh = w * 9 // 16
                im = im.crop((0, (h - nh) // 2, w, (h - nh) // 2 + nh))
        for size in SIZES:
            out = OUT / f'{src.stem}-{size[0]}.webp'
            if out.exists() and out.stat().st_mtime >= src.stat().st_mtime:
                continue
            im.resize(size, Image.Resampling.LANCZOS).save(out, 'WEBP', quality=QUALITY, method=6)
            made.append(out)
    return made


def main(argv: list[str]) -> int:
    if len(argv) < 2:
        print(__doc__)
        return 2
    folder = Path(argv[1])
    names = argv[2:] or sorted(p.stem for p in folder.glob('*.png'))
    OUT.mkdir(parents=True, exist_ok=True)
    total = 0
    for name in names:
        src = folder / f'{name}.png'
        if not src.exists():
            print(f'missing: {src}')
            continue
        for out in convert(src):
            total += out.stat().st_size
            print(f'{out.name:40} {out.stat().st_size // 1024:4d} KB')
    print(f'{total / 1024 / 1024:.1f} MB written')
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv))

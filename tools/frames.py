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

        python3 tools/frames.py <folder> --covers
writes the cover picture of every photo in src/data/photos.json that names a "frame":
public/photos/<photo>.jpg (1600 x 800, the top of the frame, so the hair is never cut), -960.jpg and
-640.jpg (640 x 427, the man's side of the picture), and sets the size. "flip": true mirrors the frame
so the man stands on the right (the home page's "Cover story" badge sits top-left); "focus": "right"
says which side the man is on, for the crops here and for object-position on the page.
"""
import json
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


ROOT = Path(__file__).resolve().parent.parent
PHOTOS = ROOT / 'public' / 'photos'


def cover(src: Path, photo: str, flip: bool = False, focus: str = 'left') -> None:
    with Image.open(src) as im:
        im = im.convert('RGB')
        w, h = im.size
        # A 2:1 band from the top of the picture: the head keeps its hair, the cape loses its hem.
        band = im.crop((0, 0, w, w // 2)).resize((1600, 800), Image.Resampling.LANCZOS)
        if flip:
            band = band.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
        band.save(PHOTOS / f'{photo}.jpg', 'JPEG', quality=86, optimize=True, progressive=True)
        band.resize((960, 480), Image.Resampling.LANCZOS).save(PHOTOS / f'{photo}-960.jpg', 'JPEG', quality=84, optimize=True, progressive=True)
        # The card picture is 3:2 and keeps the man's side of the frame.
        box = (400, 0, 1600, 800) if focus == 'right' else (0, 0, 1200, 800)
        band.crop(box).resize((640, 427), Image.Resampling.LANCZOS).save(PHOTOS / f'{photo}-640.jpg', 'JPEG', quality=84, optimize=True, progressive=True)


def covers(folder: Path) -> int:
    photos_path = ROOT / 'src' / 'data' / 'photos.json'
    photos = json.load(open(photos_path))
    for photo, one in photos.items():
        if 'frame' not in one:
            continue
        src = folder / f"{one['frame']}.png"
        if not src.exists():
            print(f'missing: {src}')
            continue
        cover(src, photo, bool(one.get('flip')), one.get('focus', 'left'))
        one.update({'width': 1600, 'height': 800})
        print(f'{photo:36} <- {src.name}')
    photos_path.write_text(json.dumps(photos, indent=2) + '\n')
    return 0


def main(argv: list[str]) -> int:
    if len(argv) < 2:
        print(__doc__)
        return 2
    folder = Path(argv[1])
    if argv[2:] == ['--covers']:
        return covers(folder)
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

"""앱 아이콘 만들기: 웹 게임의 파비콘과 같은 원화(solitaire_web 의 solitaire/scripts/icon-src.jpg)를 쓴다 (Pillow 필요).

    python tools/gen-icon.py <solitaire_web 저장소>

적응형 아이콘의 두 층(108dp)을 만든다. 기기가 가운데 72dp 를 원이나 둥근 네모로 잘라 보이므로, 왕관과 카드는 어떤 모양에서도
잘리지 않는 지름 66dp 의 원 안에 둔다. 프리셀의 scripts/gen-icon.py 와 같은 방식이다.
"""
import pathlib
import sys

from PIL import Image, ImageChops, ImageDraw, ImageFilter

if len(sys.argv) != 2:
    sys.exit(__doc__)
RES = pathlib.Path(__file__).resolve().parent.parent / "app" / "src" / "main" / "res"
SS = 4
SRC = Image.open(pathlib.Path(sys.argv[1]) / "solitaire" / "scripts" / "icon-src.jpg").convert("RGB")


def saved(img, path, **how):
    img.save(path, **how)
    print(f"{path.relative_to(RES)} ({path.stat().st_size} bytes)")


def masked(img, size, ratio):
    """모서리를 둥글린다. ratio 0.5 는 원이다."""
    big = size * SS
    img = img.convert("RGB").resize((big, big), Image.LANCZOS)
    mask = Image.new("L", (big, big), 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, big - 1, big - 1), int(big * ratio), fill=255)
    img.putalpha(mask)
    return img.resize((size, size), Image.LANCZOS)


def cut_card():
    """바탕에서 왕관과 카드만 오린다. 바탕은 초록이 가장 센 곳이고 가장자리에서 이어져 있다(카드 안은 건드리지 않는다)."""
    r, g, b = SRC.split()
    green = ImageChops.subtract(g, ImageChops.lighter(r, b)).point(lambda v: 255 if v > 8 else 0)
    w, h = SRC.size
    for corner in ((0, 0), (w - 1, 0), (0, h - 1), (w - 1, h - 1)):
        if green.getpixel(corner) == 255:
            ImageDraw.floodfill(green, corner, 128)
    mask = green.point(lambda v: 0 if v == 128 else 255).filter(ImageFilter.MedianFilter(5)).filter(ImageFilter.MinFilter(3))
    card = SRC.convert("RGBA")
    card.putalpha(mask.filter(ImageFilter.GaussianBlur(0.7)))
    box = mask.getbbox()
    # 가운데에서 가장 먼 점까지의 거리: 이것이 안전한 원에 들어가야 한다
    cx, cy = (box[0] + box[2]) / 2, (box[1] + box[3]) / 2
    px = mask.load()
    far = max(((x - cx) ** 2 + (y - cy) ** 2) ** 0.5 for y in range(box[1], box[3]) for x in range(box[0], box[2]) if px[x, y])
    return card, (cx, cy), far


def app_layers(size=432):
    """적응형 아이콘의 앞(카드와 그림자)과 뒤(초록 바탕). 432px = 108dp × 4."""
    card, (cx, cy), far = cut_card()
    k = (size * 33 / 108) / far
    small = card.resize((round(card.width * k), round(card.height * k)), Image.LANCZOS)
    front = Image.new("RGBA", (size, size))
    front.paste(small, (round(size / 2 - cx * k), round(size / 2 - cy * k)))
    shade = Image.new("RGBA", (size, size), (2, 30, 14, 0))
    shade.putalpha(ImageChops.offset(front.getchannel("A"), 0, size // 90).filter(ImageFilter.GaussianBlur(size / 80)).point(lambda v: v * 6 // 10))
    front = Image.alpha_composite(shade, front)
    # radial_gradient: 가운데 0, 가장자리 255
    t = Image.radial_gradient("L").resize((size, size), Image.BICUBIC)
    back = Image.composite(Image.new("RGB", (size, size), "#07401f"), Image.new("RGB", (size, size), "#239a4a"), t)
    return front, back


front, back = app_layers()
saved(front, RES / "mipmap-xxxhdpi" / "ic_launcher_foreground.webp", lossless=True)
saved(back, RES / "mipmap-xxxhdpi" / "ic_launcher_background.webp", quality=95)
seen = Image.alpha_composite(back.convert("RGBA"), front).crop((72, 72, 360, 360))      # 기기가 보이는 가운데 72dp
for density, size in (("mdpi", 48), ("hdpi", 72), ("xhdpi", 96), ("xxhdpi", 144), ("xxxhdpi", 192)):
    saved(masked(seen, size, 0.2), RES / f"mipmap-{density}" / "ic_launcher.png", optimize=True)
    saved(masked(seen, size, 0.5), RES / f"mipmap-{density}" / "ic_launcher_round.png", optimize=True)

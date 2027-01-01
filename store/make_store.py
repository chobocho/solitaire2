"""Play 스토어 등록 이미지 만들기 (Pillow 필요).

    python store/make_store.py <solitaire_web 저장소>

raw/ 의 S25 실제 캡처(1080x2340), raw/tablet/ 의 Tab S8 실제 캡처(1600x2560)와 게임(solitaire_web)의 원화로 만든다. 새 화면을 찍으면 raw/ 의 파일만 바꾸고 다시 돌린다.
- icon_512.png        앱 아이콘 (512x512). 모서리는 Play 가 둥글린다
- feature_1024x500.png 그래픽 이미지
- phone_N_*.jpg       휴대전화 스크린샷 (1440x2560, 9:16). 캡처는 줄이거나 늘이지 않고, 상태바만 잘라 그대로 넣는다
- tablet_N_*.jpg      태블릿 스크린샷 (1800x3200, 9:16). 7인치와 10인치 칸에 함께 쓴다. 태블릿에는 상태바가 없어 자르지 않는다
"""
import pathlib
import sys
from concurrent.futures import ProcessPoolExecutor

from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = pathlib.Path(__file__).resolve().parent
if len(sys.argv) != 2:
    sys.exit(__doc__)
WEB = pathlib.Path(sys.argv[1]) / "solitaire"
RAW = HERE / "raw"
FONT = "C:/Windows/Fonts/NotoSansKR-VF.ttf"
STATUS_BAR = 96                      # 캡처 위쪽 상태바 높이
GOLD, WHITE = (240, 205, 112), (255, 255, 255)

SHOTS = [                            # (raw 이름, 제목, 배경 타일)
    ("title", "어디서나 한 판, 솔리테어", "felt"),
    ("play", "큰 숫자로 시원하게", "felt"),
    ("deal", "난이도로 고르는 새 판", "felt"),
    ("blue", "그림 카드와 파란 펠트", "blue"),
    ("decorate", "내 취향대로 화면 꾸미기", "felt"),
    ("help", "처음이어도 쉬운 도움말", "felt"),
]
TABLET_TITLES = {                    # 태블릿에서 다르게 쓰는 제목. 나머지는 SHOTS 와 같다
    "title": "태블릿에서도 한 판, 솔리테어",
    "play": "넓은 화면에서 시원하게",
    "blue": "기분 따라 파란 펠트",
}


def font(size, weight=800):
    f = ImageFont.truetype(FONT, size)
    f.set_variation_by_axes([weight])
    return f


def tiled(size, name, dark):
    """펠트 타일을 깔고 가장자리를 어둡게 한다."""
    tile = Image.open(WEB / f"asset/img/bg_{name}.webp").convert("RGB")
    bg = Image.new("RGB", size)
    for y in range(0, size[1], tile.height):
        for x in range(0, size[0], tile.width):
            bg.paste(tile, (x, y))
    glow = Image.new("L", (size[0] // 8, size[1] // 8), 0)
    w, h = glow.size
    ImageDraw.Draw(glow).ellipse((-w * .15, -h * .15, w * 1.15, h * 1.15), fill=255)
    glow = glow.filter(ImageFilter.GaussianBlur(min(w, h) / 5)).resize(size)
    return Image.composite(bg, Image.blend(bg, Image.new("RGB", size), dark), glow)


def rounded(img, radius):
    mask = Image.new("L", (img.width * 2, img.height * 2), 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, mask.width - 1, mask.height - 1), radius * 2, fill=255)
    img = img.convert("RGBA")
    img.putalpha(mask.resize(img.size, Image.LANCZOS))
    return img


def framed(img, radius, border):
    """검은 테두리를 두른 폰 모양."""
    body = rounded(Image.new("RGB", (img.width + border * 2, img.height + border * 2), (14, 16, 20)), radius + border)
    body.alpha_composite(rounded(img, radius), (border, border))
    return body


def shadowed(canvas, img, xy, blur, dy, alpha=150):
    sh = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
    sh.paste((0, 0, 0, alpha), (xy[0], xy[1] + dy), img.getchannel("A"))
    canvas.alpha_composite(sh.filter(ImageFilter.GaussianBlur(blur)))
    canvas.alpha_composite(img, xy)


def screen(name):
    im = Image.open(RAW / f"{name}.png").convert("RGB")
    return im.crop((0, STATUS_BAR, im.width, im.height))


def save(img, name, **how):
    img.convert("RGB").save(HERE / name, **how)
    print(f"{name} {img.size} {(HERE / name).stat().st_size // 1024} KB")


def shot(out, size, img, title, bg, gold, text, bottom):
    """펠트 바탕에 제목을 쓰고 그 아래에 화면을 원본 크기로 얹는다."""
    W, H = size
    c = tiled(size, bg, .55).convert("RGBA")
    s = framed(img, 44, 14)
    x, y = (W - s.width) // 2, H - s.height - bottom
    shadowed(c, s, (x, y), 28, 14)
    d, f = ImageDraw.Draw(c), font(text)
    cx, cy = W // 2, y // 2 + 4
    d.text((cx, cy + 5), title, font=f, fill=(0, 0, 0, 150), anchor="mm")
    d.text((cx, cy), title, font=f, fill=GOLD if gold else WHITE, anchor="mm")
    save(c, out, quality=95, subsampling=0)


def phone_shot(i, name, title, bg):
    shot(f"phone_{i}_{name}.jpg", (1440, 2560), screen(name), title, bg, i % 2, 96, 34)


def tablet_shot(i, name, title, bg):
    img = Image.open(RAW / "tablet" / f"{name}.png").convert("RGB")
    shot(f"tablet_{i}_{name}.jpg", (1800, 3200), img, TABLET_TITLES.get(name, title), bg, i % 2, 120, 86)


def feature():
    W, H, k = 1024, 500, 2
    felt = tiled((W * k, H * k), "felt", .5)
    c = Image.blend(felt, Image.new("RGB", felt.size, (8, 48, 29)), .62).convert("RGBA")    # 로고의 바탕색에 맞춘다
    board = Image.open(RAW / "play.png").convert("RGB").crop((0, STATUS_BAR, 1080, 1500))
    phone = framed(board, 40, 14).rotate(-8, Image.BICUBIC, expand=True)
    phone = phone.resize((int(phone.width * .74), int(phone.height * .74)), Image.LANCZOS)
    shadowed(c, phone, (W * k - phone.width - 40, 70), 26, 16)
    logo = Image.open(WEB / "asset/ui/logo.webp").convert("RGBA")
    logo = logo.resize((1116, 930), Image.LANCZOS)
    fade = Image.new("L", logo.size, 0)          # 로고의 네모난 바탕이 펠트에 스며들게
    ImageDraw.Draw(fade).rounded_rectangle((50, 36, logo.width - 51, logo.height - 37), 160, fill=255)
    logo.putalpha(fade.filter(ImageFilter.GaussianBlur(22)))
    c.alpha_composite(logo, (24, (H * k - logo.height) // 2))
    save(c.resize((W, H), Image.LANCZOS), "feature_1024x500.png")


def icon():
    save(Image.open(WEB / "scripts/icon-src.jpg").resize((512, 512), Image.LANCZOS), "icon_512.png")


if __name__ == "__main__":
    with ProcessPoolExecutor(4) as pool:
        jobs = [pool.submit(icon), pool.submit(feature)]
        jobs += [pool.submit(phone_shot, n, *shot) for n, shot in enumerate(SHOTS, 1)]
        jobs += [pool.submit(tablet_shot, n, *shot) for n, shot in enumerate(SHOTS, 1)]
        for job in jobs:
            job.result()

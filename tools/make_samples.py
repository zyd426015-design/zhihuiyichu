"""畫出範例資料用的 5 張示例服裝圖（扁平插畫，不是商品照片）。

需要 Python 3 和 Pillow（pip install pillow）。
用法：python tools/make_samples.py [輸出資料夾]
不給輸出資料夾時，圖片會存到專案根目錄（index.html 旁邊）。

注意：index.html 的去背是把底色 BG 變透明。改了 BG，
index.html 裡 #remove-bg 濾鏡的數字也要跟著改。
"""
import math
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

OUT = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parent.parent
S = 2                      # 先畫 2 倍大再縮小，讓邊緣平滑
W = H = 600
BG = (236, 233, 227)

# 「示例圖」字樣用的中文字型：依序找 Windows、macOS、Linux 常見字型
FONT_CANDIDATES = [
    "C:/Windows/Fonts/msjh.ttc",
    "C:/Windows/Fonts/msyh.ttc",
    "/System/Library/Fonts/PingFang.ttc",
    "/System/Library/Fonts/STHeiti Medium.ttc",
    "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc",
    "/usr/share/fonts/noto-cjk/NotoSansCJK-Regular.ttc",
]


def load_font(size):
    for path in FONT_CANDIDATES:
        if Path(path).exists():
            return ImageFont.truetype(path, size)
    print("找不到中文字型，「示例圖」字樣可能無法正確顯示")
    return ImageFont.load_default(size)


FONT = load_font(22 * S)


def P(pts):
    return [(x * S, y * S) for x, y in pts]


def arc(cx, cy, rx, ry, a0, a1, n=24):
    """角度：0 = 右，90 = 下。"""
    return [
        (cx + rx * math.cos(math.radians(a0 + (a1 - a0) * i / n)),
         cy + ry * math.sin(math.radians(a0 + (a1 - a0) * i / n)))
        for i in range(n + 1)
    ]


def canvas():
    img = Image.new("RGB", (W * S, H * S), BG)
    shadow = Image.new("L", img.size, 0)
    ImageDraw.Draw(shadow).ellipse(P([(160, 490), (440, 524)]), fill=110)
    shadow = shadow.filter(ImageFilter.GaussianBlur(14 * S))
    img.paste((205, 200, 192), mask=shadow)
    return img, ImageDraw.Draw(img)


def poly(d, pts, fill, outline=None, width=3):
    d.polygon(P(pts), fill=fill, outline=outline, width=width * S if outline else 0)


def line(d, pts, fill, width=3):
    d.line(P(pts), fill=fill, width=width * S, joint="curve")


def finish(img, name):
    d = ImageDraw.Draw(img)
    d.text((W * S - 24 * S, H * S - 20 * S), "示例圖", font=FONT,
           fill=(138, 133, 124), anchor="rs")
    img.resize((W, H), Image.LANCZOS).save(OUT / name, "JPEG", quality=90)
    print("saved", OUT / name)


NECK = arc(300, 110, 45, 40, 180, 0)


def long_sleeve_body(width_pad=0):
    p = width_pad
    return [
        (345, 110), (420 + p, 128), (468 + p, 170), (505 + p, 440), (462 + p, 452),
        (412 + p, 236), (412 + p, 482), (188 - p, 482), (188 - p, 236),
        (138 - p, 452), (95 - p, 440), (132 - p, 170), (180 - p, 128), (255, 110),
    ] + NECK


def cuff_bands(p=0):
    right = [(501 + p, 410), (505 + p, 440), (462 + p, 452), (455 + p, 422)]
    left = [(600 - x, y) for x, y in right]
    return right, left


# ---- A：白色圓領短袖T恤 ----
def tshirt():
    img, d = canvas()
    body = [
        (345, 110), (420, 128), (492, 195), (455, 250), (408, 222), (410, 482),
        (190, 482), (192, 222), (145, 250), (108, 195), (180, 128), (255, 110),
    ] + NECK
    poly(d, body, (250, 250, 247), (182, 176, 166))
    line(d, arc(300, 110, 45, 40, 180, 0), (226, 222, 214), 9)
    line(d, [(447, 238), (409, 212)], (214, 210, 202), 2)
    line(d, [(153, 238), (191, 212)], (214, 210, 202), 2)
    line(d, [(191, 466), (409, 466)], (214, 210, 202), 2)
    finish(img, "wardrobe_A.jpg")


# ---- B：黑色長袖針織衫 ----
def sweater():
    img, d = canvas()
    poly(d, long_sleeve_body(), (46, 46, 48), (26, 26, 28))
    rib = (62, 62, 65)
    for band in cuff_bands():
        poly(d, band, rib)
    poly(d, [(188, 450), (412, 450), (412, 482), (188, 482)], rib)
    for x in range(196, 412, 10):
        line(d, [(x, 452), (x, 480)], (40, 40, 42), 1)
    line(d, arc(300, 110, 45, 40, 180, 0), rib, 11)
    for i in range(1, 12):                       # 針織紋路
        x = 188 + i * 20
        line(d, [(x, 250), (x, 444)], (54, 54, 57), 1)
    finish(img, "wardrobe_B.jpg")


# ---- C：淺藍色牛仔外套 ----
def jacket():
    img, d = canvas()
    blue, dark, edge = (143, 179, 209), (122, 158, 190), (95, 128, 160)
    stitch, metal = (214, 176, 112), (196, 158, 88)
    poly(d, long_sleeve_body(width_pad=6), blue, edge)
    for band in cuff_bands(6):
        poly(d, band, dark, edge, 2)
    poly(d, [(182, 450), (418, 450), (418, 482), (182, 482)], dark, edge, 2)
    line(d, [(300, 150), (300, 482)], edge, 3)
    line(d, [(188, 205), (300, 205)], stitch, 2)        # 胸前接縫
    line(d, [(300, 205), (412, 205)], stitch, 2)
    for x0 in (212, 328):                               # 胸前口袋
        poly(d, [(x0, 225), (x0 + 60, 225), (x0 + 60, 290), (x0, 290)], blue, stitch, 2)
        poly(d, [(x0, 225), (x0 + 60, 225), (x0 + 60, 246), (x0 + 30, 258), (x0, 246)], dark, stitch, 2)
        d.ellipse(P([(x0 + 25, 241), (x0 + 35, 251)]), fill=metal)
    poly(d, [(255, 108), (300, 152), (268, 198), (224, 128)], dark, edge, 2)   # 領子
    poly(d, [(345, 108), (300, 152), (332, 198), (376, 128)], dark, edge, 2)
    for y in (225, 290, 355, 420, 466):                 # 鈕扣
        d.ellipse(P([(301, y - 7), (315, y + 7)]), fill=metal, outline=(150, 118, 60), width=S)
    finish(img, "wardrobe_C.jpg")


def pants(name, color, band, detail, edge, legs, waist, pleats=True, creases=False):
    img, d = canvas()
    poly(d, legs, color, edge)
    poly(d, waist, band, edge)
    top = waist[2][1]
    line(d, [(318, top), (318, top + 72), (300, top + 92)], detail, 3)      # 前襠
    line(d, [(waist[0][0] + 40, top), (waist[0][0] + 8, top + 64)], detail, 3)   # 口袋
    line(d, [(waist[1][0] - 40, top), (waist[1][0] - 8, top + 64)], detail, 3)
    for x in (waist[0][0] + 18, 262, 338, waist[1][0] - 18):              # 皮帶環
        poly(d, [(x - 4, 86), (x + 4, 86), (x + 4, top + 6), (x - 4, top + 6)], band, edge, 2)
    if pleats:
        line(d, [(252, top), (242, 300)], detail, 2)
        line(d, [(348, top), (358, 300)], detail, 2)
    if creases:
        line(d, [(250, top + 16), (250, 494)], detail, 2)
        line(d, [(350, top + 16), (350, 494)], detail, 2)
    finish(img, name)


tshirt()
sweater()
jacket()

# ---- L1-01：卡其色寬褲 ----
pants("item_L1-01.jpg",
      color=(196, 167, 123), band=(184, 154, 108), detail=(160, 132, 90), edge=(143, 117, 80),
      legs=[(198, 126), (402, 126), (440, 500), (312, 500), (300, 240), (288, 500), (160, 500)],
      waist=[(200, 92), (400, 92), (402, 126), (198, 126)])

# ---- L2-01：黑色直筒褲 ----
pants("item_L2-01.jpg",
      color=(45, 45, 48), band=(56, 56, 59), detail=(76, 76, 80), edge=(28, 28, 30),
      legs=[(210, 124), (390, 124), (392, 500), (310, 500), (300, 232), (290, 500), (208, 500)],
      waist=[(212, 92), (388, 92), (390, 124), (210, 124)],
      pleats=False, creases=True)

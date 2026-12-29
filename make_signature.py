# -*- coding: utf-8 -*-
"""生成手写风格电子签名图片（透明背景 PNG）。

思路：逐字用楷体渲染，每个字施加轻微随机旋转与位移，模拟真人手写的不整齐；
      再叠加墨色深浅与轻微墨晕，最后整体小幅倾斜。固定种子保证可复现。
"""
import random
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageFilter

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "resources" / "signatures"
OUT.mkdir(parents=True, exist_ok=True)

FONT = "C:/Windows/Fonts/simkai.ttf"   # 楷体，最接近手写
INK = (18, 28, 58)                      # 钢笔蓝黑色
SIZE = 110


def make(name: str, filename: str, seed: int):
    rnd = random.Random(seed)
    font = ImageFont.truetype(FONT, SIZE)

    # 逐字测量并渲染到透明小图
    char_imgs = []
    for ch in name:
        bb = font.getbbox(ch)
        w = bb[2] - bb[0] + 16
        h = bb[3] - bb[1] + 16
        ci = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        d = ImageDraw.Draw(ci)
        # 墨色深浅随机
        shade = tuple(max(0, min(255, c + rnd.randint(-10, 10))) for c in INK)
        d.text((8 - bb[0], 8 - bb[1]), ch, font=font, fill=shade + (255,))
        # 每字轻微旋转
        ci = ci.rotate(rnd.uniform(-7, 7), resample=Image.BICUBIC, expand=True)
        char_imgs.append(ci)

    # 拼接，字符间距带随机扰动（收紧字距，模拟连笔签名）
    gap = rnd.randint(-14, -6)
    total_w = sum(c.width for c in char_imgs) + gap * (len(char_imgs) - 1) + 30
    total_h = max(c.height for c in char_imgs) + 40
    canvas = Image.new("RGBA", (total_w, total_h), (0, 0, 0, 0))
    x = 15
    for ci in char_imgs:
        y = rnd.randint(6, 18)
        canvas.alpha_composite(ci, (x, y))
        x += ci.width + gap + rnd.randint(-3, 4)

    # 整体倾斜
    canvas = canvas.rotate(-4, resample=Image.BICUBIC, expand=True, fillcolor=(0, 0, 0, 0))

    # 轻微墨晕：对 alpha 做极小模糊后锐化，保留笔锋
    alpha = canvas.getchannel("A").filter(ImageFilter.GaussianBlur(0.5))
    canvas.putalpha(alpha)

    # 裁掉多余透明边
    bbox = canvas.getbbox()
    if bbox:
        canvas = canvas.crop(bbox)

    path = OUT / filename
    canvas.save(path)
    print("saved", path, canvas.size)
    return path


if __name__ == "__main__":
    make("张新旭", "signature_学生_张新旭.png", seed=20261221)
    make("张利军", "signature_教师_张利军.png", seed=20261222)

# -*- coding: utf-8 -*-
"""연구진이 제공한 실제 사진을 칸 비율에 맞게 가공(잘림 없이 전체를 보이고, 빈 양옆은 같은 사진을 흐리게 확장).
내용을 새로 만들거나 바꾸지 않고 자르기·크기·밝기만 조정한다."""
import os
from PIL import Image, ImageFilter, ImageEnhance

def fit_blur(src, ratio, out, inset=8, scale=2.0):
    im = Image.open(src).convert('RGB')
    w, h = im.size
    im = im.crop((inset, inset, w - inset, h - inset))            # 둥근 모서리 흰 테두리 제거
    im = im.resize((int(im.width * scale), int(im.height * scale)), Image.LANCZOS)
    im = ImageEnhance.Contrast(im).enhance(1.05); im = ImageEnhance.Sharpness(im).enhance(1.3)
    H = im.height; W = int(round(H * ratio))
    if W < im.width:                                              # 칸이 더 세로형이면 높이 기준 대신 너비 기준
        W = im.width; H = int(round(W / ratio))
    bg = im.resize((W, int(W * im.height / im.width)) if W / H > im.width / im.height else (int(H * im.width / im.height), H), Image.LANCZOS)
    bg = bg.crop(((bg.width - W) // 2, (bg.height - H) // 2, (bg.width - W) // 2 + W, (bg.height - H) // 2 + H))
    bg = ImageEnhance.Brightness(bg.filter(ImageFilter.GaussianBlur(28))).enhance(0.55)
    bg.paste(im, ((W - im.width) // 2, (H - im.height) // 2))
    bg.save(out)
    return out

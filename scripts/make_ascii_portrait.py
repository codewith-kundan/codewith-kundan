#!/usr/bin/env python3
"""
Generate a high-clarity, full-color ASCII code portrait from a source photo
and person segmentation mask. Saves full-res PNG (930x948) and retina JPEG (620x632, 4:4:4).
"""
from __future__ import annotations

from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parent.parent
SRC_DIR = ROOT / "assets" / "source"
FONT_PATH = "/System/Library/Fonts/Menlo.ttc"  # index 1 = Menlo Bold

RAMP_CODE = list(".,:;!i+*/?{}[]()01xvcz#%&8MW@$")
BG_CHARS = list("01{}[]<>/\\|;:,.+-=*")


def dilate_foreground_rgb(orig_arr: np.ndarray, core_mask: np.ndarray, steps: int = 10) -> np.ndarray:
    fg_rgb = orig_arr.copy()
    valid = core_mask.copy()
    for _ in range(steps):
        if valid.all():
            break
        acc = np.zeros_like(fg_rgb)
        cnt = np.zeros(valid.shape, dtype=np.float32)
        for dy, dx in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
            sv = np.roll(np.roll(valid, dy, axis=0), dx, axis=1)
            srgb = np.roll(np.roll(fg_rgb, dy, axis=0), dx, axis=1)
            if dy == 1:
                sv[0, :] = False
            elif dy == -1:
                sv[-1, :] = False
            if dx == 1:
                sv[:, 0] = False
            elif dx == -1:
                sv[:, -1] = False
            acc += srgb * sv[:, :, None]
            cnt += sv
        fill_now = (~valid) & (cnt > 0)
        fg_rgb[fill_now] = acc[fill_now] / cnt[fill_now, None]
        valid = valid | fill_now
    return np.clip(fg_rgb, 0, 255).astype(np.uint8)


def boost_rgb_vivid(rgb: np.ndarray, lum: float) -> tuple[float, float, float]:
    r, g, b = float(rgb[0]), float(rgb[1]), float(rgb[2])
    is_blue_jersey = (b > r + 8) and (b > g + 3)
    is_gold = (r > 125 and g > 105 and b < 95)

    if is_gold:
        r = min(255.0, r * 1.50 + 40)
        g = min(255.0, g * 1.40 + 24)
        b = min(255.0, b * 0.76)
    elif is_blue_jersey:
        r = min(255.0, r * 1.26 + 20)
        g = min(255.0, g * 1.74 + 42)
        b = min(255.0, b * 2.28 + 74)
    else:
        if lum > 0.20:
            # Clear, bright, natural warm skin tones
            r = min(255.0, r * 1.30 + 20)
            g = min(255.0, g * 1.22 + 13)
            b = min(255.0, b * 1.13 + 8)
        else:
            # Hair / eyes / mustache — crisp cool indigo-charcoal contrast
            r = min(255.0, r * 1.16 + 16)
            g = min(255.0, g * 1.30 + 25)
            b = min(255.0, b * 1.65 + 46)
    return r, g, b


def generate_colorful_ascii(
    img_path: Path,
    mask_path: Path,
    out_png: Path,
    out_jpg: Path,
    cols: int = 102,
    rows: int = 64,
    out_w: int = 930,
    out_h: int = 948,
) -> None:
    orig = Image.open(img_path).convert("RGB")
    mask = Image.open(mask_path).convert("L")

    # Fill interior Nike swoosh notch & clean outer boundary
    mask_filled = mask.filter(ImageFilter.MaxFilter(7)).filter(ImageFilter.MinFilter(7))
    m_arr = np.maximum(np.array(mask), np.array(mask_filled) * 0.96).astype(np.uint8)
    mask_eroded = Image.fromarray(m_arr).filter(ImageFilter.MinFilter(5))
    core = np.array(mask_eroded) > 150

    clean_fg = Image.fromarray(dilate_foreground_rgb(np.array(orig, dtype=np.float32), core, steps=10))
    mask_disp = Image.fromarray(m_arr).filter(ImageFilter.MinFilter(3))

    # Portrait crop centered on face, shoulders, France jersey swoosh & rooster emblem
    crop_box = (78, 166, 248, 340)  # 170 x 174 (matches 310x316 aspect ratio)
    portrait = clean_fg.crop(crop_box)
    pmask = mask_disp.crop(crop_box)

    p_enh = portrait.filter(ImageFilter.UnsharpMask(radius=1.4, percent=215, threshold=2))
    p_enh = ImageEnhance.Color(p_enh).enhance(1.54)
    p_enh = ImageEnhance.Contrast(p_enh).enhance(1.22)
    p_enh = ImageEnhance.Brightness(p_enh).enhance(1.11)

    small = np.array(p_enh.resize((cols, rows), Image.Resampling.LANCZOS), dtype=np.float32)
    smask = np.array(pmask.resize((cols, rows), Image.Resampling.LANCZOS), dtype=np.float32) / 255.0

    # Deep Obsidian Carbon canvas with studio cyan/violet radial ambiance
    yy, xx = np.mgrid[0:out_h, 0:out_w]
    nx = (xx / out_w) - 0.5
    ny = (yy / out_h) - 0.45
    spot = np.clip(1.0 - np.sqrt((nx / 0.56) ** 2 + (ny / 0.58) ** 2), 0.0, 1.0) ** 1.7
    g_l = np.clip(1.0 - np.sqrt(((xx / out_w - 0.20) / 0.45) ** 2 + ((yy / out_h - 0.32) / 0.50) ** 2), 0, 1) ** 2
    g_r = np.clip(1.0 - np.sqrt(((xx / out_w - 0.80) / 0.45) ** 2 + ((yy / out_h - 0.42) / 0.50) ** 2), 0, 1) ** 2

    base = np.zeros((out_h, out_w, 3), dtype=np.float32)
    base[:, :, 0] = 6 + spot * 10 + g_r * 28
    base[:, :, 1] = 10 + spot * 23 + g_l * 30 + g_r * 8
    base[:, :, 2] = 18 + spot * 44 + g_l * 50 + g_r * 28
    canvas = Image.fromarray(np.clip(base, 0, 255).astype(np.uint8))

    # Gentle adaptive underglow: 19% over face/head for crystal-clear facial recognition, 11% on jersey for crisp code texture
    p_hi = np.array(p_enh.resize((out_w, out_h), Image.Resampling.LANCZOS), dtype=np.float32)
    m_hi = (
        np.array(
            pmask.resize((out_w, out_h), Image.Resampling.LANCZOS).filter(ImageFilter.GaussianBlur(radius=2.5)),
            dtype=np.float32,
        )
        / 255.0
    )
    head_zone = np.clip(1.0 - ((yy / out_h - 0.34) / 0.24) ** 2, 0.0, 1.0)
    underglow_map = 0.11 + 0.08 * head_zone
    arr = np.array(canvas, dtype=np.float32)
    blend = (m_hi * underglow_map)[:, :, None]
    arr = arr * (1.0 - blend) + p_hi * blend
    canvas = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8))

    cw = out_w / cols
    ch = out_h / rows
    font_size = max(7, int(round(ch * 1.09)))
    font = ImageFont.truetype(FONT_PATH, font_size, index=1)

    txt_layer = Image.new("RGBA", (out_w, out_h), (0, 0, 0, 0))
    tdraw = ImageDraw.Draw(txt_layer)

    lum = (0.299 * small[:, :, 0] + 0.587 * small[:, :, 1] + 0.114 * small[:, :, 2]) / 255.0
    fg_lums = lum[smask > 0.55]
    p5, p95 = np.percentile(fg_lums, [4, 96]) if len(fg_lums) > 20 else (0.05, 0.90)

    bbox = font.getbbox("@")
    gw = bbox[2] - bbox[0]
    gh = bbox[3] - bbox[1]

    for r in range(rows):
        for c in range(cols):
            m = smask[r, c]
            rgb = small[r, c]
            L = float(lum[r, c])
            x = c * cw + (cw - gw) * 0.5 - bbox[0]
            y = r * ch + (ch - gh) * 0.5 - bbox[1]

            if m >= 0.48:
                Ln = float(np.clip((L - p5) / max(0.15, (p95 - p5)), 0.0, 1.0))
                rr, gg, bb = boost_rgb_vivid(rgb, L)

                # Subtle cyan/warm rim light right on silhouette edge
                edge = float(np.clip(1.0 - abs(m - 0.65) * 4.0, 0.0, 1.0)) * 0.34
                if c < cols * 0.5:
                    rr = rr * (1 - edge) + 56 * edge
                    gg = gg * (1 - edge) + 218 * edge
                    bb = bb * (1 - edge) + 255 * edge
                else:
                    rr = rr * (1 - edge) + 255 * edge
                    gg = gg * (1 - edge) + 175 * edge
                    bb = bb * (1 - edge) + 88 * edge

                idx = int(np.clip((Ln ** 0.84) * (len(RAMP_CODE) - 1), 0, len(RAMP_CODE) - 1))
                ch_sym = RAMP_CODE[idx]
                alpha = int(np.clip(m * 270, 205, 255))
                tdraw.text((x, y), ch_sym, font=font, fill=(int(rr), int(gg), int(bb), alpha))
            else:
                hval = r * 31 + c * 17 + (r ^ c) * 7
                if hval % 5 == 0:
                    continue
                ch_sym = BG_CHARS[hval % len(BG_CHARS)]
                dx = (c / cols - 0.5) * 2
                dy = (r / rows - 0.5) * 2
                fade = max(0.18, 1.0 - 0.50 * (dx * dx + dy * dy))
                t = c / cols
                br = int((30 + 50 * t) * fade)
                bg = int((94 - 28 * t) * fade)
                bb = int((136 - 14 * t) * fade)
                tdraw.text((x, y), ch_sym, font=font, fill=(br, bg, bb, 162))

    glow_layer = txt_layer.filter(ImageFilter.GaussianBlur(radius=0.72))
    canvas = Image.alpha_composite(canvas.convert("RGBA"), glow_layer)
    canvas = Image.alpha_composite(canvas, txt_layer).convert("RGB")

    out_png.parent.mkdir(parents=True, exist_ok=True)
    canvas.save(out_png, "PNG", optimize=True)
    # 2x Retina 620x632 with 4:4:4 chroma subsampling (subsampling=0) keeps colored ASCII glyphs razor sharp!
    retina = canvas.resize((620, 632), Image.Resampling.LANCZOS)
    retina = ImageEnhance.Sharpness(retina).enhance(1.08)
    retina.save(out_jpg, "JPEG", quality=92, subsampling=0, optimize=True)
    print(f"Saved {out_png} ({out_png.stat().st_size:,} B) & {out_jpg} ({out_jpg.stat().st_size:,} B)")


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="Generate a full-color ASCII code portrait from a photo and mask.")
    parser.add_argument("--input", required=True, help="Path to source portrait photo")
    parser.add_argument("--mask", required=True, help="Path to grayscale foreground person mask PNG")
    parser.add_argument("--out-png", default=str(SRC_DIR / "portrait-ascii.png"), help="Output high-res PNG path")
    parser.add_argument("--out-jpg", default=str(SRC_DIR / "portrait.jpg"), help="Output 2x retina JPEG path")
    args = parser.parse_args()

    generate_colorful_ascii(
        Path(args.input),
        Path(args.mask),
        Path(args.out_png),
        Path(args.out_jpg),
    )

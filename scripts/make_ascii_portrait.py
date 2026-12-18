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


def boost_rgb_vivid(rgb: np.ndarray, lum: float, r_frac: float) -> tuple[float, float, float]:
    r, g, b = float(rgb[0]), float(rgb[1]), float(rgb[2])

    # Smooth weights separating lit navy/blue fabric, warm skin tones, and dark hair/shadows
    blue_w = float(np.clip(((b - r) + 2.0) / 14.0, 0.0, 1.0) * np.clip(((b - g) + 4.0) / 10.0, 0.0, 1.0))
    skin_w = float(np.clip(((r - b) - 24.0) / 26.0, 0.0, 1.0) * np.clip((lum - 0.22) / 0.10, 0.0, 1.0))
    if r_frac < 0.29:
        skin_w *= float(np.clip((r_frac - 0.22) / 0.07, 0.0, 1.0))

    blue_c = (min(255.0, r * 0.92 + 22.0), min(255.0, g * 1.40 + 44.0), min(255.0, b * 1.88 + 64.0))
    skin_c = (min(255.0, r * 1.24 + 26.0), min(255.0, g * 1.17 + 16.0), min(255.0, b * 1.08 + 10.0))

    torso_boost = float(np.clip((r_frac - 0.54) / 0.10, 0.0, 1.0))
    dark_c = (
        min(255.0, r * 0.95 + 34.0 + 6.0 * torso_boost),
        min(255.0, g * 1.25 + 52.0 + 16.0 * torso_boost),
        min(255.0, b * 1.75 + 90.0 + 34.0 * torso_boost),
    )

    base_w = max(0.0, 1.0 - max(blue_w, skin_w))
    tot = blue_w + skin_w + base_w
    rr = (blue_w * blue_c[0] + skin_w * skin_c[0] + base_w * dark_c[0]) / tot
    gg = (blue_w * blue_c[1] + skin_w * skin_c[1] + base_w * dark_c[1]) / tot
    bb = (blue_w * blue_c[2] + skin_w * skin_c[2] + base_w * dark_c[2]) / tot
    return rr, gg, bb


def generate_colorful_ascii(
    img_path: Path,
    mask_path: Path,
    out_png: Path,
    out_jpg: Path | None = None,
    crop_box: tuple[int, int, int, int] = (100, 38, 336, 278),
    cols: int = 102,
    rows: int = 64,
    out_w: int = 930,
    out_h: int = 948,
) -> None:
    orig = Image.open(img_path).convert("RGB")
    mask = Image.open(mask_path).convert("L")

    # Clean foreground silhouette mask & dilate foreground RGB to prevent dark background halo
    mask_filled = mask.filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.MinFilter(5))
    m_arr = np.maximum(np.array(mask), np.array(mask_filled) * 0.96).astype(np.uint8)
    mask_eroded = Image.fromarray(m_arr).filter(ImageFilter.MinFilter(3))
    core = np.array(mask_eroded) > 150

    clean_fg = Image.fromarray(dilate_foreground_rgb(np.array(orig, dtype=np.float32), core, steps=10))
    mask_disp = Image.fromarray(m_arr).filter(ImageFilter.MinFilter(3))

    portrait = clean_fg.crop(crop_box)
    pmask = mask_disp.crop(crop_box)

    # Gentle shadow recovery so dark hair curls and shadowed shirt folds stay crisp
    p_arr = np.array(portrait, dtype=np.float32) / 255.0
    p_lum = 0.299 * p_arr[:, :, 0] + 0.587 * p_arr[:, :, 1] + 0.114 * p_arr[:, :, 2]
    lift = 1.0 + 0.48 * np.exp(-((p_lum / 0.22) ** 2))
    portrait_lifted = Image.fromarray((np.clip(p_arr * lift[:, :, None], 0.0, 1.0) * 255.0).astype(np.uint8))

    p_enh = portrait_lifted.filter(ImageFilter.UnsharpMask(radius=1.4, percent=210, threshold=2))
    p_enh = ImageEnhance.Color(p_enh).enhance(1.38)
    p_enh = ImageEnhance.Contrast(p_enh).enhance(1.18)
    p_enh = ImageEnhance.Brightness(p_enh).enhance(1.06)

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

    # Gentle adaptive underglow for facial recognition while keeping crisp code texture
    p_hi = np.array(p_enh.resize((out_w, out_h), Image.Resampling.LANCZOS), dtype=np.float32)
    m_hi = (
        np.array(
            pmask.resize((out_w, out_h), Image.Resampling.LANCZOS).filter(ImageFilter.GaussianBlur(radius=2.5)),
            dtype=np.float32,
        )
        / 255.0
    )
    head_zone = np.clip(1.0 - ((yy / out_h - 0.36) / 0.25) ** 2, 0.0, 1.0)
    underglow_map = 0.12 + 0.10 * head_zone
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
    p5, p95 = np.percentile(fg_lums, [3, 97]) if len(fg_lums) > 20 else (0.05, 0.90)

    bbox = font.getbbox("@")
    gw = bbox[2] - bbox[0]
    gh = bbox[3] - bbox[1]

    for r in range(rows):
        r_frac = r / rows
        for c in range(cols):
            m = smask[r, c]
            rgb = small[r, c]
            L = float(lum[r, c])
            x = c * cw + (cw - gw) * 0.5 - bbox[0]
            y = r * ch + (ch - gh) * 0.5 - bbox[1]

            if m >= 0.48:
                Ln = float(np.clip((L - p5) / max(0.15, (p95 - p5)), 0.0, 1.0))
                rr, gg, bb = boost_rgb_vivid(rgb, L, r_frac)

                # Subtle cyan/warm rim light right on silhouette edge
                edge = float(np.clip(1.0 - abs(m - 0.68) * 3.6, 0.0, 1.0)) * 0.40
                if c < cols * 0.5:
                    rr = rr * (1 - edge) + 56 * edge
                    gg = gg * (1 - edge) + 218 * edge
                    bb = bb * (1 - edge) + 255 * edge
                else:
                    rr = rr * (1 - edge) + 255 * edge
                    gg = gg * (1 - edge) + 178 * edge
                    bb = bb * (1 - edge) + 92 * edge

                Ln_mapped = 0.16 + 0.84 * (Ln ** 0.72) if (r_frac > 0.56 or r_frac < 0.28) else (Ln ** 0.78)
                idx = int(np.clip(Ln_mapped * (len(RAMP_CODE) - 1), 0, len(RAMP_CODE) - 1))
                ch_sym = RAMP_CODE[idx]
                alpha = int(np.clip(m * 270, 215, 255))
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
    if out_jpg is not None:
        # 2x Retina 620x632 with 4:4:4 chroma subsampling (subsampling=0) keeps colored ASCII glyphs razor sharp!
        retina = canvas.resize((620, 632), Image.Resampling.LANCZOS)
        retina = ImageEnhance.Sharpness(retina).enhance(1.08)
        retina.save(out_jpg, "JPEG", quality=92, subsampling=0, optimize=True)
        print(f"Saved {out_png} ({out_png.stat().st_size:,} B) & {out_jpg} ({out_jpg.stat().st_size:,} B)")
    else:
        print(f"Saved {out_png} ({out_png.stat().st_size:,} B)")


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="Generate a full-color ASCII code portrait from a photo and mask.")
    parser.add_argument("--input", required=True, help="Path to source portrait photo")
    parser.add_argument("--mask", required=True, help="Path to grayscale foreground person mask PNG")
    parser.add_argument("--crop", default="100,38,336,278", help="Crop box x0,y0,x1,y1 matching portrait aspect ratio")
    parser.add_argument("--out-png", default=str(SRC_DIR / "portrait-ascii.png"), help="Output high-res PNG path")
    parser.add_argument("--out-jpg", default=None, help="Optional 2x retina JPEG path")
    args = parser.parse_args()

    crop_tuple = tuple(int(v.strip()) for v in args.crop.split(","))
    generate_colorful_ascii(
        Path(args.input),
        Path(args.mask),
        Path(args.out_png),
        Path(args.out_jpg) if args.out_jpg else None,
        crop_box=crop_tuple,
    )

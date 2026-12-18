#!/usr/bin/env python3
"""
Unified 3D + Terminal Animated GitHub Profile SVG Generator (100% GitHub-Native SMIL + CSS).
Generates 6 cohesive, 60 FPS animated SVGs (zero JavaScript inside SVGs):
  1. assets/hero-3d.svg           — Framed Real Portrait + Block-ASCII Wordmark + Floating Spec Chips
  2. assets/ascii-terminal-3d.svg — Upgraded High-Contrast 2-Column Developer Profile & Zsh Terminal
  3. assets/stack-3d.svg          — 4 Elevated 3D Glass Architecture Pods + Tactile Keycaps + Optical Data Bus
  4. assets/projects-3d.svg       — 4 Beveled 3D Browser-Frame Cards with Real Live Project Screenshots
  5. assets/stats-3d.svg          — 3D Isometric Commit Pillars + Language Spectrum + Auto-Synced KPIs
  6. assets/footer-3d.svg         — Animated Radar Sweep + ASCII Orbital Horizon Footer

Usage:
  python3 scripts/build_3d_profile.py
  python3 scripts/build_3d_profile.py --theme obsidian-cyan   # default (Carbon & Ice Cyan)
  python3 scripts/build_3d_profile.py --theme solar-amber
  python3 scripts/build_3d_profile.py --theme emerald-void
"""
from __future__ import annotations

import argparse
import base64
import io
from pathlib import Path
from xml.sax.saxutils import escape
from PIL import Image, ImageEnhance

THEMES = {
    "obsidian-cyan": {
        "name": "Obsidian Carbon",
        "bg": "#0c0e13",
        "card": "#131720",
        "card_alt": "#0e1118",
        "chip": "#0a0d12",
        "border": "#242a38",
        "border_soft": "#1b202c",
        "border_glow": "#38bdf8",
        "primary": "#38bdf8",
        "secondary": "#a78bfa",
        "accent": "#f59e0b",
        "success": "#34d399",
        "danger": "#f87171",
        "text": "#f8fafc",
        "body": "#cbd5e1",
        "muted": "#8892a4",
        "dim": "#5a6478",
        "swatches": ["#38bdf8", "#a78bfa", "#f59e0b", "#34d399", "#f87171", "#f8fafc", "#94a3b8", "#242a38"],
    },
    "solar-amber": {
        "name": "Solar Amber",
        "bg": "#100d0b",
        "card": "#191411",
        "card_alt": "#130f0d",
        "chip": "#0d0a08",
        "border": "#2f251e",
        "border_soft": "#221b15",
        "border_glow": "#f59e0b",
        "primary": "#f59e0b",
        "secondary": "#fb7185",
        "accent": "#38bdf8",
        "success": "#4ade80",
        "danger": "#f87171",
        "text": "#faf5f0",
        "body": "#d6cbc2",
        "muted": "#a6978b",
        "dim": "#6e6157",
        "swatches": ["#f59e0b", "#fb7185", "#38bdf8", "#4ade80", "#f87171", "#faf5f0", "#a6978b", "#2f251e"],
    },
    "emerald-void": {
        "name": "Emerald Void",
        "bg": "#080f0d",
        "card": "#0f1b18",
        "card_alt": "#0b1412",
        "chip": "#060c0a",
        "border": "#1b332c",
        "border_soft": "#12241f",
        "border_glow": "#10b981",
        "primary": "#10b981",
        "secondary": "#2dd4bf",
        "accent": "#fbbf24",
        "success": "#34d399",
        "danger": "#f87171",
        "text": "#ecfdf5",
        "body": "#c4ddd3",
        "muted": "#82a699",
        "dim": "#4b6d61",
        "swatches": ["#10b981", "#2dd4bf", "#fbbf24", "#34d399", "#f87171", "#ecfdf5", "#82a699", "#1b332c"],
    },
}


def esc(s: str) -> str:
    return escape(s).replace(" ", "&#160;")


def load_preview_data_uri(path: Path) -> str:
    b64 = base64.b64encode(path.read_bytes()).decode("ascii")
    return f"data:image/jpeg;base64,{b64}"


def load_cropped_portrait_uri(image_path: Path, tw: int = 620, th: int = 632) -> str:
    raw = Image.open(image_path).convert("RGB")
    w, h = raw.size
    target_ar = tw / th
    if abs((w / h) - target_ar) > 0.02:
        if w / h > target_ar:
            nw = int(h * target_ar)
            x0 = (w - nw) // 2
            raw = raw.crop((x0, 0, x0 + nw, h))
        else:
            nh = int(w / target_ar)
            y0 = max(0, int((h - nh) * 0.14))
            raw = raw.crop((0, y0, w, min(h, y0 + nh)))
    if raw.size != (tw, th):
        raw = raw.resize((tw, th), Image.Resampling.LANCZOS)
        raw = ImageEnhance.Sharpness(raw).enhance(1.06)
    buf = io.BytesIO()
    raw.save(buf, "JPEG", quality=90, subsampling=0, optimize=True)
    return "data:image/jpeg;base64," + base64.b64encode(buf.getvalue()).decode("ascii")


# ---------------------------------------------------------------------------
# 1. Hero — Framed Real Portrait + Block-ASCII Wordmark + Floating Spec Chips
# ---------------------------------------------------------------------------
def build_hero_3d(t: dict, image_path: Path) -> str:
    width, height = 960, 356
    portrait_uri = load_cropped_portrait_uri(image_path) if image_path.exists() else ""
    ix, iy, iw, ih = 46, 20, 310, 316
    img_elem = (
        f'      <image href="{portrait_uri}" x="{ix}" y="{iy}" width="{iw}" height="{ih}" preserveAspectRatio="xMidYMid slice"/>'
        if portrait_uri
        else f'      <rect x="{ix}" y="{iy}" width="{iw}" height="{ih}" fill="{t["card_alt"]}"/>'
    )

    return f"""<?xml version="1.0" encoding="utf-8"?>
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" width="{width}" height="{height}">
  <defs>
    <radialGradient id="coreHalo" cx="50%" cy="50%" r="50%">
      <stop offset="0%" stop-color="{t['primary']}" stop-opacity="0.20"/>
      <stop offset="55%" stop-color="{t['secondary']}" stop-opacity="0.05"/>
      <stop offset="100%" stop-color="{t['bg']}" stop-opacity="0"/>
    </radialGradient>
    <linearGradient id="bgGrad" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="{t['bg']}"/>
      <stop offset="100%" stop-color="{t['card']}"/>
    </linearGradient>
    <linearGradient id="accentBar" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="{t['primary']}"/>
      <stop offset="55%" stop-color="{t['secondary']}"/>
      <stop offset="100%" stop-color="{t['accent']}"/>
    </linearGradient>
    <linearGradient id="sheenGrad" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#ffffff" stop-opacity="0"/>
      <stop offset="50%" stop-color="#ffffff" stop-opacity="0.10"/>
      <stop offset="100%" stop-color="#ffffff" stop-opacity="0"/>
    </linearGradient>
    <linearGradient id="imgBottomVig" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="{t['bg']}" stop-opacity="0"/>
      <stop offset="100%" stop-color="{t['bg']}" stop-opacity="0.52"/>
    </linearGradient>
    <clipPath id="cardClip"><rect x="1" y="1" width="{width - 2}" height="{height - 2}" rx="16"/></clipPath>
    <clipPath id="portraitClip"><rect x="{ix}" y="{iy}" width="{iw}" height="{ih}" rx="14"/></clipPath>
    <clipPath id="ruleClip"><rect x="0" y="158" width="490" height="2.5" rx="1.25"/></clipPath>
    <style>
      .sans {{ font-family: -apple-system, BlinkMacSystemFont, 'Inter', 'Segoe UI', Helvetica, Arial, sans-serif; }}
      .mono {{ font-family: 'JetBrains Mono', 'Fira Code', 'SF Mono', Menlo, Consolas, monospace; white-space: pre; }}
      @keyframes blink {{ 0%, 100% {{ opacity: 1; }} 50% {{ opacity: 0; }} }}
      @keyframes sheenSweep {{ 0% {{ transform: translateX(-260px) skewX(-20deg); }} 42%, 100% {{ transform: translateX(520px) skewX(-20deg); }} }}
      @keyframes borderBreath {{ 0%, 100% {{ stroke-opacity: 0.32; }} 50% {{ stroke-opacity: 0.80; }} }}
      @keyframes cardFloatSubtle {{ 0%, 100% {{ transform: translateY(0px); }} 50% {{ transform: translateY(-3px); }} }}
      @keyframes barScan {{ 0% {{ transform: translateX(-140px); opacity: 0; }} 20%, 80% {{ opacity: 1; }} 100% {{ transform: translateX(490px); opacity: 0; }} }}
      .sheen {{ animation: sheenSweep 7.2s ease-in-out infinite; }}
      .blink {{ animation: blink 1.05s step-end infinite; }}
      .rim-pulse {{ animation: borderBreath 4.5s ease-in-out infinite; }}
      .spec-1 {{ animation: cardFloatSubtle 4.2s ease-in-out infinite; }}
      .spec-2 {{ animation: cardFloatSubtle 4.2s ease-in-out 0.45s infinite; }}
      .spec-3 {{ animation: cardFloatSubtle 4.2s ease-in-out 0.9s infinite; }}
      .bar-glint {{ animation: barScan 4.2s cubic-bezier(0.4, 0, 0.2, 1) infinite; }}
    </style>
  </defs>

  <g clip-path="url(#cardClip)">
    <rect x="0" y="0" width="{width}" height="{height}" fill="url(#bgGrad)"/>
    <circle cx="{ix + iw / 2:.1f}" cy="{iy + ih / 2:.1f}" r="185" fill="url(#coreHalo)"/>

    <!-- Left Panel: 3D-Framed Real Portrait -->
    <rect x="{ix + 5}" y="{iy + 8}" width="{iw}" height="{ih}" rx="14" fill="#000000" opacity="0.48"/>
    <g clip-path="url(#portraitClip)">
      <rect x="{ix}" y="{iy}" width="{iw}" height="{ih}" fill="{t['card_alt']}"/>
{img_elem}
      <rect x="{ix}" y="{iy + ih - 42}" width="{iw}" height="42" fill="url(#imgBottomVig)"/>
      <rect x="{ix}" y="{iy}" width="130" height="{ih}" fill="url(#sheenGrad)" class="sheen"/>
      <path d="M {ix + 10} {iy + 24} V {iy + 10} H {ix + 24} M {ix + iw - 24} {iy + 10} H {ix + iw - 10} V {iy + 24} M {ix + 10} {iy + ih - 24} V {iy + ih - 10} H {ix + 24} M {ix + iw - 24} {iy + ih - 10} H {ix + iw - 10} V {iy + ih - 24}" fill="none" stroke="{t['primary']}" stroke-width="1.3" opacity="0.65"/>
    </g>
    <line x1="{ix + 20}" y1="{iy + 0.8}" x2="{ix + iw - 20}" y2="{iy + 0.8}" stroke="url(#accentBar)" stroke-width="1.6" opacity="0.85"/>
    <rect x="{ix}" y="{iy}" width="{iw}" height="{ih}" rx="14" fill="none" stroke="{t['border']}" stroke-width="1.2"/>

    <line x1="404" y1="30" x2="404" y2="{height - 30}" stroke="{t['border']}" stroke-width="1"/>

    <!-- Right Panel: ASCII Wordmark + Identity -->
    <g transform="translate(434, 0)">
      <text x="0" y="78" fill="url(#accentBar)" font-size="22" font-weight="800" class="mono">{esc("█▄▀ █ █ █▄ █ █▀▄ ▄▀█ █▄ █")}</text>
      <text x="0" y="103" fill="{t['text']}" font-size="22" font-weight="800" class="mono">{esc("█ █ █▄█ █ ▀█ █▄▀ █▀█ █ ▀█")}<tspan fill="{t['primary']}" class="blink">&#160;█</tspan></text>

      <text x="2" y="138" fill="{t['primary']}" font-size="15" font-weight="600" class="sans">Kundan Prasad Raut  <tspan fill="{t['dim']}">/</tspan>  <tspan fill="{t['body']}" class="mono">@codewith-kundan</tspan></text>

      <rect x="0" y="158" width="490" height="2.5" rx="1.25" fill="url(#accentBar)" opacity="0.75"/>
      <g clip-path="url(#ruleClip)">
        <rect x="0" y="157" width="90" height="4" fill="#ffffff" opacity="0.85" class="bar-glint"/>
      </g>

      <text x="0" y="192" fill="{t['body']}" font-size="14.2" class="sans">Full-Stack &amp; 3D WebGL Developer crafting orbital situational awareness</text>
      <text x="0" y="214" fill="{t['muted']}" font-size="14.2" class="sans">platforms, interactive Three.js interfaces, and NITR campus systems.</text>

      <g transform="translate(0, 248)">
        <g class="spec-1">
          <rect x="0" y="0" width="150" height="52" rx="10" fill="{t['card_alt']}" stroke="{t['border']}" stroke-width="1"/>
          <line x1="12" y1="1" x2="138" y2="1" stroke="{t['primary']}" stroke-width="1.3" opacity="0.7"/>
          <text x="14" y="21" fill="{t['dim']}" font-size="10" font-weight="700" letter-spacing="0.8" class="mono">3D GRAPHICS</text>
          <text x="14" y="40" fill="{t['text']}" font-size="13" font-weight="600" class="sans">Three.js / WebGL</text>
        </g>
        <g transform="translate(168, 0)">
          <g class="spec-2">
            <rect x="0" y="0" width="150" height="52" rx="10" fill="{t['card_alt']}" stroke="{t['border']}" stroke-width="1"/>
            <line x1="12" y1="1" x2="138" y2="1" stroke="{t['secondary']}" stroke-width="1.3" opacity="0.7"/>
            <text x="14" y="21" fill="{t['dim']}" font-size="10" font-weight="700" letter-spacing="0.8" class="mono">CORE STACK</text>
            <text x="14" y="40" fill="{t['text']}" font-size="13" font-weight="600" class="sans">TS · React · Py</text>
          </g>
        </g>
        <g transform="translate(336, 0)">
          <g class="spec-3">
            <rect x="0" y="0" width="154" height="52" rx="10" fill="{t['card_alt']}" stroke="{t['border']}" stroke-width="1"/>
            <line x1="12" y1="1" x2="142" y2="1" stroke="{t['accent']}" stroke-width="1.3" opacity="0.75"/>
            <text x="14" y="21" fill="{t['dim']}" font-size="10" font-weight="700" letter-spacing="0.8" class="mono">FLAGSHIPS</text>
            <text x="14" y="40" fill="{t['accent']}" font-size="13" font-weight="700" class="sans">ORBIT · UDAAN</text>
          </g>
        </g>
      </g>
    </g>
  </g>

  <rect x="1" y="1" width="{width - 2}" height="{height - 2}" rx="16" fill="none" stroke="{t['border_glow']}" stroke-width="1.2" class="rim-pulse"/>
</svg>
"""


# ---------------------------------------------------------------------------
# 2. Section 01 — Upgraded High-Contrast Editorial Spec Sheet & Terminal
#    (Better colors, clean Inter sans 14.5px values, tracked mono labels, no dot clutter!)
# ---------------------------------------------------------------------------
def build_ascii_terminal_3d(t: dict) -> str:
    width, height = 960, 294

    left_items = [
        ("NAME", "Kundan Prasad Raut", t["primary"]),
        ("CAMPUS", "NIT Rourkela", t["primary"]),
        ("CLUB", "UDAAN — Aeromodelling & Robotics", t["accent"]),
        ("SYSTEM", "macOS & Linux  ·  Zsh", t["secondary"]),
        ("EDITORS", "VS Code, Neovim", t["success"]),
    ]

    right_items = [
        ("CORE LANGS", "TypeScript, JavaScript, Python, C++", t["primary"]),
        ("3D & WEBGL", "Three.js, React Three Fiber, WebGL", t["accent"]),
        ("BACKEND", "FastAPI, Node.js, Express, REST", t["success"]),
        ("CLOUD & DB", "Supabase, Firebase, Docker, Vercel", t["secondary"]),
        ("FOCUS NOW", "Orbital Mechanics (SGP4) & 3D Web", t["primary"]),
    ]

    def render_spec_col(items: list[tuple[str, str, str]], x0: float, col_w: float) -> str:
        out = []
        y = 84
        row_h = 33
        for idx, (label, val, dot_col) in enumerate(items):
            if idx > 0:
                out.append(f'    <line x1="{x0}" y1="{y - 21}" x2="{x0 + col_w}" y2="{y - 21}" stroke="{t["border_soft"]}" stroke-width="1"/>')
            out.append(
                f'    <circle cx="{x0 + 5}" cy="{y - 4.5}" r="2.6" fill="{dot_col}"/>\n'
                f'    <text x="{x0 + 18}" y="{y}" fill="{t["muted"]}" font-size="11" font-weight="700" letter-spacing="1.1" class="mono">{escape(label)}</text>\n'
                f'    <text x="{x0 + col_w}" y="{y}" text-anchor="end" fill="{t["text"]}" font-size="14.5" font-weight="600" class="sans">{escape(val)}</text>'
            )
            y += row_h
        return "\n".join(out)

    left_svg = render_spec_col(left_items, 28, 430)
    right_svg = render_spec_col(right_items, 502, 430)

    swatches = [
        f'    <rect x="{740 + idx * 24}" y="256" width="18" height="10" rx="2.5" fill="{c}"/>'
        for idx, c in enumerate(t["swatches"])
    ]

    return f"""<?xml version="1.0" encoding="utf-8"?>
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" width="{width}" height="{height}">
  <defs>
    <clipPath id="termClip"><rect x="1" y="1" width="{width - 2}" height="{height - 2}" rx="16"/></clipPath>
    <linearGradient id="scanGrad" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="{t['primary']}" stop-opacity="0"/>
      <stop offset="50%" stop-color="{t['primary']}" stop-opacity="0.045"/>
      <stop offset="100%" stop-color="{t['primary']}" stop-opacity="0"/>
    </linearGradient>
    <style>
      .sans {{ font-family: -apple-system, BlinkMacSystemFont, 'Inter', 'Segoe UI', Helvetica, Arial, sans-serif; }}
      .mono {{ font-family: 'JetBrains Mono', 'Fira Code', 'SF Mono', Menlo, Consolas, monospace; white-space: pre; }}
      @keyframes scanMove {{ 0% {{ transform: translateY(-48px); }} 100% {{ transform: translateY({height + 48}px); }} }}
      @keyframes blink {{ 0%, 100% {{ opacity: 1; }} 50% {{ opacity: 0; }} }}
      .scanline {{ animation: scanMove 7s linear infinite; }}
      .blink {{ animation: blink 1s step-end infinite; }}
    </style>
  </defs>

  <g clip-path="url(#termClip)">
    <rect x="0" y="0" width="{width}" height="{height}" fill="{t['bg']}"/>

    <!-- Top Terminal Bar -->
    <rect x="0" y="0" width="{width}" height="46" fill="{t['card']}"/>
    <line x1="0" y1="46" x2="{width}" y2="46" stroke="{t['border']}" stroke-width="1"/>
    <text x="28" y="28" fill="{t['muted']}" font-size="12" font-weight="700" letter-spacing="1.4" class="mono">01 // PROFILE &amp; SYSTEM</text>
    <text x="{width - 28}" y="28" text-anchor="end" font-size="12.5" font-weight="700" class="mono"><tspan fill="{t['primary']}">codewith-kundan</tspan><tspan fill="{t['dim']}">@</tspan><tspan fill="{t['accent']}">nitr</tspan></text>

    <rect x="0" y="0" width="{width}" height="46" fill="url(#scanGrad)" class="scanline"/>

    <!-- Center Divider -->
    <line x1="480" y1="64" x2="480" y2="226" stroke="{t['border']}" stroke-width="1"/>

    <!-- Two Clean Typographic Columns -->
{left_svg}
{right_svg}

    <!-- Bottom Terminal Prompt Strip -->
    <rect x="0" y="238" width="{width}" height="56" fill="{t['card_alt']}"/>
    <line x1="0" y1="238" x2="{width}" y2="238" stroke="{t['border']}" stroke-width="1"/>
    <text x="28" y="271" font-size="13.5" class="mono"><tspan fill="{t['success']}" font-weight="700">➜&#160;</tspan><tspan fill="{t['primary']}" font-weight="700">~/codewith-kundan</tspan><tspan fill="{t['body']}">&#160;&#160;git&#160;push&#160;origin&#160;main</tspan><tspan fill="{t['primary']}" class="blink">&#160;█</tspan></text>
    <g>
{chr(10).join(swatches)}
    </g>
  </g>

  <rect x="1" y="1" width="{width - 2}" height="{height - 2}" rx="16" fill="none" stroke="{t['border']}" stroke-width="1.2"/>
</svg>
"""


# ---------------------------------------------------------------------------
# 3. Section 02 — Redesigned 3D Layered Architecture Pods + Optical Data Bus
#    (Matches the sleek 3D glass card language of Hero, Projects & Telemetry!)
# ---------------------------------------------------------------------------
def build_stack_3d(t: dict) -> str:
    width, height = 960, 296

    pods = [
        {
            "num": "01",
            "title": "LANGUAGES",
            "accent": t["primary"],
            "items": [("TypeScript", "Primary"), ("JavaScript", "ES2025"), ("Python", "Systems / API"), ("C / C++", "Core")],
            "x": 24,
            "delay": "0s",
        },
        {
            "num": "02",
            "title": "FRONTEND & 3D",
            "accent": t["accent"],
            "items": [("React 19", "UI Engine"), ("Three.js", "3D WebGL"), ("Vite", "Bundler"), ("Tailwind CSS", "Styling")],
            "x": 258,
            "delay": "1.2s",
        },
        {
            "num": "03",
            "title": "BACKEND & API",
            "accent": t["success"],
            "items": [("FastAPI", "Python Async"), ("Node.js", "Runtime"), ("Express", "REST API"), ("JWT / Auth", "Security")],
            "x": 492,
            "delay": "2.4s",
        },
        {
            "num": "04",
            "title": "CLOUD & OPS",
            "accent": t["secondary"],
            "items": [("Supabase", "Postgres"), ("Firebase", "Hosting"), ("Docker", "Containers"), ("Vercel", "Edge Deploy")],
            "x": 726,
            "delay": "3.6s",
        },
    ]

    pw, ph = 210, 214
    py = 56
    pods_svg = []

    # Animated optical data-bus connectors linking Pod 1 -> 2 -> 3 -> 4
    bus_lines = []
    for idx in range(3):
        x1 = pods[idx]["x"] + pw
        x2 = pods[idx + 1]["x"]
        ym = py + ph / 2
        bus_lines.append(
            f'  <line x1="{x1}" y1="{ym:.1f}" x2="{x2}" y2="{ym:.1f}" stroke="{t["border"]}" stroke-width="1.5"/>\n'
            f'  <line x1="{x1}" y1="{ym:.1f}" x2="{x2}" y2="{ym:.1f}" stroke="{pods[idx]["accent"]}" stroke-width="2" stroke-linecap="round" class="bus-pulse" style="animation-delay: {idx * 0.6:.1f}s;"/>\n'
            f'  <circle cx="{(x1 + x2) / 2:.1f}" cy="{ym:.1f}" r="3" fill="{t["card"]}" stroke="{pods[idx]["accent"]}" stroke-width="1.3"/>'
        )

    for idx, pod in enumerate(pods):
        px = pod["x"]
        acc = pod["accent"]
        clip_id = f"podClip{idx}"

        chips_svg = []
        cy = py + 54
        for name, role in pod["items"]:
            chips_svg.append(
                f'      <!-- Recessed 3D tactile tech keycap -->\n'
                f'      <rect x="{px + 12}" y="{cy}" width="{pw - 24}" height="32" rx="8" fill="{t["chip"]}" stroke="{t["border_soft"]}" stroke-width="1"/>\n'
                f'      <line x1="{px + 20}" y1="{cy + 0.8}" x2="{px + pw - 20}" y2="{cy + 0.8}" stroke="#ffffff" stroke-opacity="0.06" stroke-width="1"/>\n'
                f'      <circle cx="{px + 24}" cy="{cy + 16}" r="3" fill="{acc}"/>\n'
                f'      <text x="{px + 36}" y="{cy + 20.5}" fill="{t["text"]}" font-size="13" font-weight="600" class="sans">{escape(name)}</text>\n'
                f'      <text x="{px + pw - 20}" y="{cy + 20}" text-anchor="end" fill="{t["dim"]}" font-size="10.2" class="mono">{escape(role)}</text>'
            )
            cy += 38

        pods_svg.append(f"""  <defs>
    <clipPath id="{clip_id}"><rect x="{px}" y="{py}" width="{pw}" height="{ph}" rx="14"/></clipPath>
  </defs>
  <!-- 3D elevated pod shadow -->
  <rect x="{px + 4}" y="{py + 7}" width="{pw}" height="{ph}" rx="14" fill="#000000" opacity="0.44"/>
  <g clip-path="url(#{clip_id})">
    <rect x="{px}" y="{py}" width="{pw}" height="{ph}" rx="14" fill="{t['card']}"/>
    <!-- Top 3D colored rim light -->
    <line x1="{px + 16}" y1="{py + 1}" x2="{px + pw - 16}" y2="{py + 1}" stroke="{acc}" stroke-width="1.8" opacity="0.82"/>
    <!-- Subtle diagonal sheen transition -->
    <rect x="{px}" y="{py}" width="80" height="{ph}" fill="url(#podSheen)" class="pod-sheen" style="animation-delay: {pod['delay']};"/>
    <!-- Pod Header -->
    <text x="{px + 14}" y="{py + 28}" fill="{acc}" font-size="11" font-weight="700" letter-spacing="1.2" class="mono">{pod['num']} // {escape(pod['title'])}</text>
    <line x1="{px + 14}" y1="{py + 40}" x2="{px + pw - 14}" y2="{py + 40}" stroke="{t['border']}" stroke-width="1"/>
{chr(10).join(chips_svg)}
  </g>
  <rect x="{px}" y="{py}" width="{pw}" height="{ph}" rx="14" fill="none" stroke="{t['border']}" stroke-width="1.1"/>""")

    return f"""<?xml version="1.0" encoding="utf-8"?>
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" width="{width}" height="{height}">
  <defs>
    <linearGradient id="podSheen" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#ffffff" stop-opacity="0"/>
      <stop offset="50%" stop-color="#ffffff" stop-opacity="0.075"/>
      <stop offset="100%" stop-color="#ffffff" stop-opacity="0"/>
    </linearGradient>
    <style>
      .sans {{ font-family: -apple-system, BlinkMacSystemFont, 'Inter', 'Segoe UI', Helvetica, Arial, sans-serif; }}
      .mono {{ font-family: 'JetBrains Mono', 'Fira Code', 'SF Mono', Menlo, Consolas, monospace; }}
      @keyframes podSweep {{ 0% {{ transform: translateX(-120px) skewX(-18deg); }} 35%, 100% {{ transform: translateX(300px) skewX(-18deg); }} }}
      @keyframes busFlow {{ 0% {{ stroke-dashoffset: 36; opacity: 0.25; }} 50% {{ opacity: 1; }} 100% {{ stroke-dashoffset: 0; opacity: 0.25; }} }}
      .pod-sheen {{ animation: podSweep 6.8s ease-in-out infinite; }}
      .bus-pulse {{ stroke-dasharray: 10 26; animation: busFlow 2.2s linear infinite; }}
    </style>
  </defs>

  <rect x="1" y="1" width="{width - 2}" height="{height - 2}" rx="16" fill="{t['bg']}" stroke="{t['border']}" stroke-width="1.2"/>
  <text x="28" y="33" fill="{t['muted']}" font-size="12" font-weight="700" letter-spacing="1.4" class="mono">02 // ARCHITECTURE &amp; TECH STACK</text>
  <line x1="306" y1="29" x2="{width - 28}" y2="29" stroke="{t['border']}" stroke-width="1"/>

{chr(10).join(bus_lines)}
{chr(10).join(pods_svg)}
</svg>
"""


# ---------------------------------------------------------------------------
# 4. Section 03 — 3D Featured Builds Matrix with REAL Project Screenshots
# ---------------------------------------------------------------------------
def build_projects_3d(t: dict, previews_dir: Path) -> str:
    width, height = 960, 676
    cards = [
        {
            "title": "ORBITGUARD",
            "subtitle": "Space Situational Awareness & SGP4 Conjunction Risk",
            "stack": "FastAPI · React · Three.js · Docker",
            "url": "orbitguard-six.vercel.app",
            "img": previews_dir / "orbitguard.jpg",
            "accent": t["primary"],
            "x": 24, "y": 56, "delay": "0s",
        },
        {
            "title": "UDAAN — NIT Rourkela",
            "subtitle": "Official Aeromodelling & Robotics Club 3D Platform",
            "stack": "TypeScript · React · Three.js · Supabase",
            "url": "udaan-web.web.app",
            "img": previews_dir / "udaan.jpg",
            "accent": t["accent"],
            "x": 492, "y": 56, "delay": "1.6s",
        },
        {
            "title": "CampusCare",
            "subtitle": "Role-Based Campus Grievance & Maintenance Portal",
            "stack": "Node.js · Express · JWT · Puppeteer",
            "url": "campuscare-theta.vercel.app",
            "img": previews_dir / "campuscare.jpg",
            "accent": t["success"],
            "x": 24, "y": 364, "delay": "3.2s",
        },
        {
            "title": "Campus Connect (Centralized)",
            "subtitle": "NIT Rourkela SAC Unified Student & Club Hub",
            "stack": "React 19 · TypeScript · Vite · Tailwind",
            "url": "centralized-portal-kappa.vercel.app",
            "img": previews_dir / "centralized.jpg",
            "accent": t["secondary"],
            "x": 492, "y": 364, "delay": "4.8s",
        },
    ]

    cw, ch = 444, 290
    cards_svg = []
    for idx, c in enumerate(cards):
        x, y = c["x"], c["y"]
        clip_id = f"pClip{idx}"
        img_clip = f"imgClip{idx}"
        data_uri = load_preview_data_uri(c["img"]) if c["img"].exists() else ""

        fx, fy, fw, fh = x + 12, y + 12, cw - 24, 174
        bar_h = 20
        ix, iy, iw, ih = fx, fy + bar_h, fw, fh - bar_h

        img_tag = (
            f'      <image href="{data_uri}" x="{ix}" y="{iy}" width="{iw}" height="{ih}" preserveAspectRatio="xMidYMid slice"/>'
            if data_uri
            else f'      <rect x="{ix}" y="{iy}" width="{iw}" height="{ih}" fill="{t["bg"]}"/>'
        )

        cards_svg.append(f"""  <defs>
    <clipPath id="{clip_id}"><rect x="{x}" y="{y}" width="{cw}" height="{ch}" rx="14"/></clipPath>
    <clipPath id="{img_clip}"><rect x="{fx}" y="{fy}" width="{fw}" height="{fh}" rx="9"/></clipPath>
  </defs>
  <rect x="{x + 4}" y="{y + 7}" width="{cw}" height="{ch}" rx="14" fill="#000000" opacity="0.44"/>
  <g clip-path="url(#{clip_id})">
    <rect x="{x}" y="{y}" width="{cw}" height="{ch}" rx="14" fill="{t['card']}"/>
    <line x1="{x + 16}" y1="{y + 1}" x2="{x + cw - 16}" y2="{y + 1}" stroke="{c['accent']}" stroke-width="1.6" opacity="0.78"/>

    <g clip-path="url(#{img_clip})">
      <rect x="{fx}" y="{fy}" width="{fw}" height="{fh}" fill="{t['bg']}"/>
      <rect x="{fx}" y="{fy}" width="{fw}" height="{bar_h}" fill="{t['card_alt']}"/>
      <circle cx="{fx + 11}" cy="{fy + 10}" r="2.7" fill="#f87171" opacity="0.8"/>
      <circle cx="{fx + 20}" cy="{fy + 10}" r="2.7" fill="#fbbf24" opacity="0.8"/>
      <circle cx="{fx + 29}" cy="{fy + 10}" r="2.7" fill="#34d399" opacity="0.8"/>
      <text x="{fx + fw / 2:.1f}" y="{fy + 13.5}" text-anchor="middle" fill="{t['muted']}" font-size="9.5" class="mono">{escape(c['url'])}</text>
      <line x1="{fx}" y1="{iy}" x2="{fx + fw}" y2="{iy}" stroke="{t['border']}" stroke-width="0.8"/>
{img_tag}
      <rect x="{ix}" y="{iy + ih - 28}" width="{iw}" height="28" fill="url(#imgVig)"/>
      <rect x="{fx}" y="{fy}" width="115" height="{fh}" fill="url(#cardSheen)" class="card-sheen" style="animation-delay: {c['delay']};"/>
      <path d="M {ix + 6} {iy + 15} V {iy + 6} H {ix + 15} M {ix + iw - 15} {iy + 6} H {ix + iw - 6} V {iy + 15} M {ix + 6} {iy + ih - 15} V {iy + ih - 6} H {ix + 15} M {ix + iw - 15} {iy + ih - 6} H {ix + iw - 6} V {iy + ih - 15}" fill="none" stroke="{c['accent']}" stroke-width="1" opacity="0.55"/>
    </g>
    <rect x="{fx}" y="{fy}" width="{fw}" height="{fh}" rx="9" fill="none" stroke="{t['border']}" stroke-width="1"/>

    <text x="{x + 16}" y="{y + 213}" fill="{t['text']}" font-size="16.5" font-weight="700" class="sans">{escape(c['title'])}</text>
    <rect x="{x + cw - 72}" y="{y + 196}" width="56" height="21" rx="10.5" fill="{t['chip']}" stroke="{t['border']}" stroke-width="1"/>
    <circle cx="{x + cw - 59}" cy="{y + 206.5}" r="3" fill="{t['success']}" class="live-dot"/>
    <text x="{x + cw - 51}" y="{y + 210}" fill="{t['success']}" font-size="9.5" font-weight="700" class="mono">LIVE</text>

    <text x="{x + 16}" y="{y + 234}" fill="{t['muted']}" font-size="12.5" class="sans">{escape(c['subtitle'])}</text>

    <rect x="{x + 14}" y="{y + 247}" width="{cw - 28}" height="27" rx="7" fill="{t['chip']}" stroke="{t['border_soft']}" stroke-width="1"/>
    <text x="{x + 24}" y="{y + 265}" fill="{c['accent']}" font-size="11.5" font-weight="600" class="mono">{escape(c['stack'])}</text>
  </g>
  <rect x="{x}" y="{y}" width="{cw}" height="{ch}" rx="14" fill="none" stroke="{t['border']}" stroke-width="1.1"/>""")

    return f"""<?xml version="1.0" encoding="utf-8"?>
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" width="{width}" height="{height}">
  <defs>
    <linearGradient id="cardSheen" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#ffffff" stop-opacity="0"/>
      <stop offset="50%" stop-color="#ffffff" stop-opacity="0.11"/>
      <stop offset="100%" stop-color="#ffffff" stop-opacity="0"/>
    </linearGradient>
    <linearGradient id="imgVig" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="{t['card']}" stop-opacity="0"/>
      <stop offset="100%" stop-color="{t['card']}" stop-opacity="0.65"/>
    </linearGradient>
    <style>
      .sans {{ font-family: -apple-system, BlinkMacSystemFont, 'Inter', 'Segoe UI', Helvetica, Arial, sans-serif; }}
      .mono {{ font-family: 'JetBrains Mono', 'Fira Code', 'SF Mono', Menlo, Consolas, monospace; }}
      @keyframes sweepCard {{ 0% {{ transform: translateX(-160px) skewX(-20deg); }} 35%, 100% {{ transform: translateX(520px) skewX(-20deg); }} }}
      @keyframes dotPulse {{ 0%, 100% {{ opacity: 1; }} 50% {{ opacity: 0.35; }} }}
      .card-sheen {{ animation: sweepCard 6.5s ease-in-out infinite; }}
      .live-dot {{ animation: dotPulse 2.4s ease-in-out infinite; }}
    </style>
  </defs>

  <rect x="1" y="1" width="{width - 2}" height="{height - 2}" rx="16" fill="{t['bg']}" stroke="{t['border']}" stroke-width="1.2"/>
  <text x="28" y="34" fill="{t['muted']}" font-size="12" font-weight="700" letter-spacing="1.4" class="mono">03 // FEATURED BUILDS</text>
  <line x1="232" y1="30" x2="{width - 28}" y2="30" stroke="{t['border']}" stroke-width="1"/>

{chr(10).join(cards_svg)}
</svg>
"""


# ---------------------------------------------------------------------------
# 5. Section 04 — 3D Commit Telemetry Pillars + Language Spectrum + KPIs
# ---------------------------------------------------------------------------
def build_stats_3d(t: dict, stats: dict) -> str:
    width, height = 960, 290
    bars = [
        ("ORBIT", 194, 118, t["primary"]),
        ("UDAAN", 40, 82, t["accent"]),
        ("CARE", 13, 54, t["success"]),
        ("PORTAL", 5, 38, t["secondary"]),
        ("ECLAB", 2, 26, t["muted"]),
    ]

    pillars_svg = []
    base_y = 220
    start_x, step_x, bw, bh = 84, 76, 22, 11
    for idx, (lbl, commits, h, col) in enumerate(bars):
        cx = start_x + idx * step_x
        top_y = base_y - h
        top_pts = f"{cx},{top_y - bh} {cx + bw},{top_y} {cx},{top_y + bh} {cx - bw},{top_y}"
        left_pts = f"{cx - bw},{top_y} {cx},{top_y + bh} {cx},{base_y + bh} {cx - bw},{base_y}"
        right_pts = f"{cx},{top_y + bh} {cx + bw},{top_y} {cx + bw},{base_y} {cx},{base_y + bh}"
        pillars_svg.append(f"""    <g class="pillar-wave" style="animation-delay: {idx * 0.34:.2f}s;">
      <polygon points="{left_pts}" fill="{col}" opacity="0.58"/>
      <polygon points="{right_pts}" fill="{col}" opacity="0.30"/>
      <polygon points="{top_pts}" fill="{col}" opacity="0.95"/>
      <text x="{cx}" y="{top_y - bh - 7}" text-anchor="middle" fill="{t['text']}" font-size="11.5" font-weight="700" class="mono">{commits}</text>
      <text x="{cx}" y="{base_y + bh + 18}" text-anchor="middle" fill="{t['muted']}" font-size="11" class="mono">{lbl}</text>
    </g>""")

    repos_s = str(stats["repos"])
    commits_s = f'{stats["commits"]:,}'
    loc_net_s = f'{stats["loc_net"]:,}'
    loc_add_s = f'+{stats["loc_add"]:,}'
    loc_del_s = f'-{stats["loc_del"]:,}'
    followers_s = str(stats["followers"])

    return f"""<?xml version="1.0" encoding="utf-8"?>
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" width="{width}" height="{height}">
  <defs>
    <clipPath id="langBarClip"><rect x="16" y="30" width="420" height="8" rx="4"/></clipPath>
    <style>
      .mono {{ font-family: 'JetBrains Mono', 'Fira Code', 'SF Mono', Menlo, Consolas, monospace; }}
      @keyframes pillarBreath {{ 0%, 100% {{ transform: translateY(0px); }} 50% {{ transform: translateY(-5px); }} }}
      @keyframes dashFlow {{ 0% {{ stroke-dashoffset: 24; }} 100% {{ stroke-dashoffset: 0; }} }}
      @keyframes shimmer {{ 0% {{ transform: translateX(-80px); }} 100% {{ transform: translateX(460px); }} }}
      .pillar-wave {{ animation: pillarBreath 3.4s cubic-bezier(0.45, 0.05, 0.55, 0.95) infinite; }}
      .flow-line {{ animation: dashFlow 1.8s linear infinite; }}
      .bar-shimmer {{ animation: shimmer 3.6s ease-in-out infinite; }}
    </style>
  </defs>

  <rect x="1" y="1" width="{width - 2}" height="{height - 2}" rx="16" fill="{t['bg']}" stroke="{t['border']}" stroke-width="1.2"/>
  <text x="28" y="32" fill="{t['muted']}" font-size="12" font-weight="700" letter-spacing="1.4" class="mono">04 // 3D COMMIT TELEMETRY &amp; LANGUAGE SPECTRUM</text>
  <line x1="428" y1="28" x2="{width - 28}" y2="28" stroke="{t['border']}" stroke-width="1"/>

  <g>
    <polygon points="36,222 438,222 416,238 58,238" fill="{t['card']}" stroke="{t['border']}" stroke-width="1"/>
{chr(10).join(pillars_svg)}
  </g>

  <line x1="454" y1="52" x2="454" y2="266" stroke="{t['border']}" stroke-width="1" stroke-dasharray="4 4" class="flow-line"/>

  <g transform="translate(478, 50)">
    <rect x="0" y="0" width="218" height="65" rx="11" fill="{t['card']}" stroke="{t['border']}" stroke-width="1"/>
    <text x="16" y="21" fill="{t['dim']}" font-size="10.5" font-weight="700" class="mono">TOTAL COMMITS</text>
    <text x="16" y="50" fill="{t['primary']}" font-size="26" font-weight="800" class="mono" id="commit_data">{commits_s}</text>

    <rect x="234" y="0" width="218" height="65" rx="11" fill="{t['card']}" stroke="{t['border']}" stroke-width="1"/>
    <text x="250" y="21" fill="{t['dim']}" font-size="10.5" font-weight="700" class="mono">REPOS · FOLLOWERS</text>
    <text x="250" y="50" fill="{t['text']}" font-size="24" font-weight="800" class="mono"><tspan id="repo_data">{repos_s}</tspan><tspan fill="{t['dim']}"> / </tspan><tspan fill="{t['accent']}" id="follower_data">{followers_s}</tspan></text>

    <rect x="0" y="77" width="452" height="65" rx="11" fill="{t['card']}" stroke="{t['border']}" stroke-width="1"/>
    <text x="16" y="98" fill="{t['dim']}" font-size="10.5" font-weight="700" class="mono">LINES OF CODE ON GITHUB (AUTO-SYNCED)</text>
    <text x="16" y="128" fill="{t['text']}" font-size="22" font-weight="800" class="mono" id="loc_data">{loc_net_s}</text>
    <text x="164" y="127" font-size="13.5" font-weight="700" class="mono">
      <tspan fill="{t['success']}" id="loc_add">{loc_add_s}</tspan>
      <tspan fill="{t['dim']}">  |  </tspan>
      <tspan fill="{t['danger']}" id="loc_del">{loc_del_s}</tspan>
    </text>

    <g transform="translate(0, 154)">
      <rect x="0" y="0" width="452" height="66" rx="11" fill="{t['card']}" stroke="{t['border']}" stroke-width="1"/>
      <text x="16" y="20" fill="{t['dim']}" font-size="10.5" font-weight="700" class="mono">LANGUAGE DISTRIBUTION</text>
      <g clip-path="url(#langBarClip)">
        <rect x="16" y="30" width="252" height="8" fill="{t['primary']}"/>
        <rect x="268" y="30" width="118" height="8" fill="{t['accent']}"/>
        <rect x="386" y="30" width="34" height="8" fill="{t['success']}"/>
        <rect x="420" y="30" width="16" height="8" fill="{t['secondary']}"/>
        <rect x="16" y="30" width="64" height="8" fill="#ffffff" opacity="0.28" class="bar-shimmer"/>
      </g>
      <text x="16" y="54" font-size="11" class="mono">
        <tspan fill="{t['primary']}">● TS 60%</tspan>
        <tspan fill="{t['accent']}">   ● JS 28%</tspan>
        <tspan fill="{t['success']}">   ● Py 8%</tspan>
        <tspan fill="{t['secondary']}">   ● CSS 4%</tspan>
      </text>
    </g>
  </g>
</svg>
"""


# ---------------------------------------------------------------------------
# 6. Section 06 — Animated Radar Sweep + ASCII Orbital Horizon Footer
# ---------------------------------------------------------------------------
def build_footer_3d(t: dict) -> str:
    width, height = 960, 118
    return f"""<?xml version="1.0" encoding="utf-8"?>
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" width="{width}" height="{height}">
  <defs>
    <linearGradient id="radarBeam" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="{t['primary']}" stop-opacity="0"/>
      <stop offset="100%" stop-color="{t['primary']}" stop-opacity="0.55"/>
    </linearGradient>
    <style>
      .mono {{ font-family: 'JetBrains Mono', 'Fira Code', 'SF Mono', Menlo, Consolas, monospace; white-space: pre; }}
      @keyframes radarSpin {{ from {{ transform: rotate(0deg); }} to {{ transform: rotate(360deg); }} }}
      @keyframes pulseRing {{ 0% {{ r: 6; opacity: 0.9; }} 100% {{ r: 30; opacity: 0; }} }}
      .radar-arm {{ transform-origin: 64px 59px; animation: radarSpin 4.5s linear infinite; }}
      .ping {{ animation: pulseRing 2.6s ease-out infinite; }}
    </style>
  </defs>

  <rect x="1" y="1" width="{width - 2}" height="{height - 2}" rx="16" fill="{t['bg']}" stroke="{t['border']}" stroke-width="1.2"/>

  <g>
    <circle cx="64" cy="59" r="32" fill="{t['card']}" stroke="{t['border']}" stroke-width="1"/>
    <circle cx="64" cy="59" r="21" fill="none" stroke="{t['border']}" stroke-width="0.8" stroke-dasharray="2 3"/>
    <circle cx="64" cy="59" r="10" fill="none" stroke="{t['border']}" stroke-width="0.8"/>
    <line x1="32" y1="59" x2="96" y2="59" stroke="{t['border']}" stroke-width="0.7"/>
    <line x1="64" y1="27" x2="64" y2="91" stroke="{t['border']}" stroke-width="0.7"/>
    <g class="radar-arm">
      <path d="M 64 59 L 64 28 A 31 31 0 0 1 90 42 Z" fill="url(#radarBeam)"/>
      <line x1="64" y1="59" x2="64" y2="28" stroke="{t['primary']}" stroke-width="1.4"/>
    </g>
    <circle cx="64" cy="59" r="6" fill="none" stroke="{t['primary']}" stroke-width="1.1" class="ping"/>
    <circle cx="64" cy="59" r="2.6" fill="{t['primary']}"/>
    <circle cx="77" cy="46" r="2" fill="{t['accent']}"/>
  </g>

  <g transform="translate(120, 0)">
    <text x="0" y="42" fill="{t['primary']}" font-size="12" class="mono">{esc("· ∘ ○ ◯ ◎ ◈ ────────────── [ CODEWITH-KUNDAN // ORBIT_LOCK ] ────────────── ◈ ◎ ◯ ○ ∘ ·")}</text>
    <text x="0" y="68" fill="{t['body']}" font-size="12" class="mono">{esc("github.com/codewith-kundan   ·   orbitguard-six.vercel.app   ·   udaan-web.web.app")}</text>
    <text x="0" y="92" fill="{t['dim']}" font-size="11" class="mono">{esc("Custom SVG Architecture & SMIL/CSS Animations · Auto-synced via GitHub Actions")}</text>
  </g>
</svg>
"""


def main():
    parser = argparse.ArgumentParser(description="Build 3D + Terminal animated GitHub profile SVGs.")
    parser.add_argument("--theme", choices=list(THEMES.keys()), default="obsidian-cyan")
    parser.add_argument("--image", default="assets/source/portrait-ascii.png", help="Source portrait for Hero image frame")
    parser.add_argument("--previews", default="assets/previews", help="Directory containing real project preview JPEGs")
    parser.add_argument("--outdir", default="assets")
    parser.add_argument("--repos", type=int, default=6)
    parser.add_argument("--commits", type=int, default=254)
    parser.add_argument("--followers", type=int, default=1)
    parser.add_argument("--loc-add", type=int, default=419163)
    parser.add_argument("--loc-del", type=int, default=94956)
    args = parser.parse_args()

    theme = THEMES[args.theme]
    stats = {
        "repos": args.repos,
        "commits": args.commits,
        "followers": args.followers,
        "loc_add": args.loc_add,
        "loc_del": args.loc_del,
        "loc_net": args.loc_add - args.loc_del,
    }

    img_path = Path(args.image)
    out_dir = Path(args.outdir)
    out_dir.mkdir(parents=True, exist_ok=True)

    outputs = {
        "hero-3d.svg": build_hero_3d(theme, img_path),
        "ascii-terminal-3d.svg": build_ascii_terminal_3d(theme),
        "stack-3d.svg": build_stack_3d(theme),
        "projects-3d.svg": build_projects_3d(theme, Path(args.previews)),
        "stats-3d.svg": build_stats_3d(theme, stats),
        "footer-3d.svg": build_footer_3d(theme),
    }

    for fname, content in outputs.items():
        path = out_dir / fname
        path.write_text(content, encoding="utf-8")
        print(f"Wrote {path} ({len(content):,} bytes)")


if __name__ == "__main__":
    main()

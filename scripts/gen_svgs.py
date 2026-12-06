#!/usr/bin/env python3
"""プロフィールREADME用のヘッダーSVGとバッジSVGを生成する"""
import pathlib
import re

SCRIPT_DIR = pathlib.Path(__file__).parent
OUT = SCRIPT_DIR.parent
BADGE_DIR = OUT / "badges"
BADGE_DIR.mkdir(exist_ok=True)

HEADER_FONT = (SCRIPT_DIR / "fonts" / "header-font.b64").read_text().strip()
BADGE_FONT = (SCRIPT_DIR / "fonts" / "badge-font.b64").read_text().strip()

# パレット
NAVY_DEEP = "#0a1228"
NAVY = "#162040"
SLATE = "#373e5a"
ACCENT = "#9dd6f0"  # 水色（旧 #daafe8）

# ---- 文字幅の概算（Noto Sans JP Bold 11px 基準） ----
def char_w(c: str) -> float:
    if c in "iljI.'":
        return 3.6
    if c in "ftr":
        return 4.8
    if c == "-":
        return 5.0
    if c == " ":
        return 3.6
    if c in "WM":
        return 11.0
    if c in "mw":
        return 10.2
    if c.isupper():
        return 8.4
    if c.isdigit():
        return 6.8
    return 6.6

def text_w(s: str, size: float = 11.0, ls: float = 0.5) -> float:
    scale = size / 11.0
    return sum(char_w(c) for c in s) * scale + ls * len(s)

FONT_STYLE = f"""<style>
    @font-face {{ font-family: 'NSJ'; font-weight: 700;
      src: url(data:font/woff2;base64,{BADGE_FONT}) format('woff2'); }}
    text {{ font: 700 11px 'NSJ', 'Noto Sans JP', -apple-system, 'Segoe UI', sans-serif; letter-spacing: 0.5px; }}
  </style>"""

def two_tone_badge(label: str, message: str, fname: str):
    """左=SLATE(白文字)、右=ACCENT(濃紺文字) の2色バッジ"""
    pad = 12
    w1 = round(text_w(label) + pad * 2)
    w2 = round(text_w(message) + pad * 2)
    w = w1 + w2
    svg = f"""<svg width="{w}" height="28" viewBox="0 0 {w} 28" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="{label}: {message}">
  {FONT_STYLE}
  <defs><clipPath id="r"><rect width="{w}" height="28" rx="4"/></clipPath></defs>
  <g clip-path="url(#r)">
    <rect width="{w1}" height="28" fill="{SLATE}"/>
    <rect x="{w1}" width="{w2}" height="28" fill="{ACCENT}"/>
  </g>
  <text x="{w1 / 2}" y="18" text-anchor="middle" fill="#ffffff">{label}</text>
  <text x="{w1 + w2 / 2}" y="18" text-anchor="middle" fill="{NAVY_DEEP}">{message}</text>
</svg>
"""
    (BADGE_DIR / fname).write_text(svg)

def solid_badge(message: str, fname: str, bg: str = ACCENT, fg: str = NAVY_DEEP):
    """単色バッジ"""
    pad = 14
    w = round(text_w(message) + pad * 2)
    svg = f"""<svg width="{w}" height="28" viewBox="0 0 {w} 28" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="{message}">
  {FONT_STYLE}
  <rect width="{w}" height="28" rx="4" fill="{bg}"/>
  <text x="{w / 2}" y="18" text-anchor="middle" fill="{fg}">{message}</text>
</svg>
"""
    (BADGE_DIR / fname).write_text(svg)

def icon_badge(text: str, icon_file: str, fname: str, bg: str, fg: str):
    """simple-icons ロゴ + テキストのSNSバッジ"""
    src = (SCRIPT_DIR / "icons" / icon_file).read_text()
    inner = re.sub(r"<title>.*?</title>", "", re.search(r"<svg[^>]*>(.*)</svg>", src, re.S).group(1))
    pad_l, icon, gap, pad_r = 11, 14, 7, 13
    tw = text_w(text)
    w = round(pad_l + icon + gap + tw + pad_r)
    tx = pad_l + icon + gap
    svg = f"""<svg width="{w}" height="28" viewBox="0 0 {w} 28" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="{text}">
  {FONT_STYLE}
  <rect width="{w}" height="28" rx="4" fill="{bg}"/>
  <g transform="translate({pad_l}, 7) scale({icon / 24})" fill="{fg}" color="{fg}">{inner}</g>
  <text x="{tx}" y="18" fill="{fg}">{text}</text>
</svg>
"""
    (BADGE_DIR / fname).write_text(svg)

# ---- 肩書きバッジ ----
two_tone_badge("JAWS-UG Sainokuni Saitama", "Organizer", "jawsug.svg")
two_tone_badge("2024-2026", "Japan AWS All Certifications Engineer", "allcert.svg")
solid_badge("AWS Community Builder Serverless", "builder.svg")

# ---- SNSバッジ ----
icon_badge("Qiita", "qiita.svg", "sns-qiita.svg", ACCENT, NAVY_DEEP)
icon_badge("X", "x.svg", "sns-x.svg", NAVY, ACCENT)
icon_badge("Speaker Deck", "speakerdeck.svg", "sns-speakerdeck.svg", SLATE, ACCENT)
icon_badge("ryotaroharada.com", "web.svg", "sns-web.svg", SLATE, ACCENT)
icon_badge("Facebook", "facebook.svg", "sns-facebook.svg", ACCENT, NAVY_DEEP)
icon_badge("LinkedIn", "linkedin.svg", "sns-linkedin.svg", NAVY, ACCENT)

# ---- ヘッダーSVG（フォント埋め込み + 水色） ----
header = f"""<svg width="854" height="230" viewBox="0 0 854 230" xmlns="http://www.w3.org/2000/svg">
  <defs>
    <linearGradient id="grad" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="{NAVY_DEEP}"/>
      <stop offset="50%" stop-color="{NAVY}"/>
      <stop offset="100%" stop-color="{SLATE}"/>
    </linearGradient>
  </defs>
  <style>
    @font-face {{ font-family: 'NSJ'; font-weight: 700;
      src: url(data:font/woff2;base64,{HEADER_FONT}) format('woff2'); }}
    .title {{ font: 700 46px 'NSJ', 'Noto Sans JP', 'Hiragino Sans', sans-serif; fill: {ACCENT}; }}
    .desc {{ font: 700 20px 'NSJ', 'Noto Sans JP', 'Hiragino Sans', sans-serif; fill: {ACCENT}; letter-spacing: 2px; }}
    .fadein {{ opacity: 0; animation: fadeIn 1.2s ease-in-out forwards; }}
    @keyframes fadeIn {{ to {{ opacity: 1; }} }}
  </style>
  <path fill="url(#grad)" opacity="0.45">
    <animate attributeName="d" dur="16s" repeatCount="indefinite"
      keyTimes="0;0.333;0.667;1" calcMode="spline"
      keySplines="0.2 0 0.2 1;0.2 0 0.2 1;0.2 0 0.2 1"
      values="M0 0L 0 205Q 213.5 170 427 200T 854 180L 854 0 Z;
              M0 0L 0 180Q 213.5 215 427 190T 854 210L 854 0 Z;
              M0 0L 0 200Q 213.5 180 427 210T 854 190L 854 0 Z;
              M0 0L 0 205Q 213.5 170 427 200T 854 180L 854 0 Z"/>
  </path>
  <path fill="url(#grad)">
    <animate attributeName="d" dur="16s" repeatCount="indefinite"
      keyTimes="0;0.333;0.667;1" calcMode="spline"
      keySplines="0.2 0 0.2 1;0.2 0 0.2 1;0.2 0 0.2 1"
      values="M0 0L 0 195Q 213.5 225 427 205T 854 215L 854 0 Z;
              M0 0L 0 210Q 213.5 185 427 210T 854 195L 854 0 Z;
              M0 0L 0 190Q 213.5 215 427 195T 854 220L 854 0 Z;
              M0 0L 0 195Q 213.5 225 427 205T 854 215L 854 0 Z"/>
  </path>
  <text class="title fadein" x="427" y="100" text-anchor="middle">Ryotaro Harada</text>
  <text class="desc fadein" x="427" y="140" text-anchor="middle">あるけみー</text>
</svg>
"""
(OUT / "header.svg").write_text(header)

for f in sorted(BADGE_DIR.iterdir()):
    print(f"{f.name}: {f.stat().st_size:,} bytes")
print(f"header.svg: {(OUT / 'header.svg').stat().st_size:,} bytes")

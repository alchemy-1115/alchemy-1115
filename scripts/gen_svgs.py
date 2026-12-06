#!/usr/bin/env python3
"""プロフィールREADME用のSVG（ヘッダー・ターミナル・リンク・資格カード）を生成する

ryotaroharada.com の見た目（白地＋青とラベンダーの光、M PLUS 2 / Inter）に合わせ、
ライト版とダーク版を assets/ に書き出す。README では <picture> で出し分ける。

実行: uv run --with 'fonttools[woff]' python scripts/gen_svgs.py
"""
import base64
import io
import pathlib
import re
import urllib.parse
import urllib.request
from xml.sax.saxutils import escape

from fontTools.ttLib import TTFont

SCRIPT_DIR = pathlib.Path(__file__).parent
OUT = SCRIPT_DIR.parent / "assets"
OUT.mkdir(exist_ok=True)

# ---- 色（ryotaroharada.com の style.css / hobby.html のトークン） ----
THEMES = {
    "light": {
        "glow_blue": "#e6f1fc",
        "glow_lavender": "#e6e3f9",
        "surface": "rgba(255,255,255,0.8)",
        "ink": "#18233a",
        "muted": "#5a6579",
        "line": "#dce3ee",
        "dots": None,
    },
    "dark": {
        "glow_blue": "#0e3358",
        "glow_lavender": "#564c90",
        "surface": "rgba(255,255,255,0.04)",
        "ink": "#e8ecf5",
        "muted": "#9aa5ba",
        "line": "#263049",
        "dots": "rgba(255,255,255,0.09)",
    },
}
GROUP_COLORS = {
    "aws": "#9cc5ea",
    "ipa": "#93cba9",
    "scrum": "#e3c672",
    "tel": "#bea3dc",
    "prog": "#ecaa84",
    "ai": "#e8a3c4",
}

UA = "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36"


class Font:
    """Google Fonts から text= でサブセットを取り、埋め込み用データと文字幅を持つ"""

    def __init__(self, family: str, weight: int, alias: str):
        self.family, self.weight, self.alias = family, weight, alias

    def load(self, text: str, latin_only: bool = False) -> "Font":
        # 欧文フォントに和文を渡すと Google Fonts が 400 を返すので、欧文だけに絞る
        chars = "".join(sorted(c for c in set(text) if not latin_only or ord(c) < 0x3000))
        q = urllib.parse.urlencode({"family": f"{self.family}:wght@{self.weight}", "text": chars})
        req = urllib.request.Request(f"https://fonts.googleapis.com/css2?{q}", headers={"User-Agent": UA})
        css = urllib.request.urlopen(req).read().decode()
        urls = re.findall(r"url\((\S+?)\) format\('woff2'\)", css)
        if len(urls) > 1:
            # text= を無視して文字種ごとに分割した CSS が返ることがある。欧文だけなら latin のファイルで足りる
            urls = re.findall(r"/\* latin \*/\s*@font-face \{[^}]*?url\((\S+?)\) format\('woff2'\)", css)
        if len(urls) != 1:
            raise RuntimeError(f"{self.family} {self.weight}: woff2 を1つに絞れない\n{css}")
        data = urllib.request.urlopen(urllib.request.Request(urls[0], headers={"User-Agent": UA})).read()
        self.b64 = base64.b64encode(data).decode()
        self.tt = TTFont(io.BytesIO(data))
        self.cmap = self.tt.getBestCmap()
        self.upm = self.tt["head"].unitsPerEm
        # 欧文フォントはフォールバック前提なので、欠けを見るのは和文も含めて取ったときだけ
        missing = {c for c in chars if not c.isspace() and ord(c) not in self.cmap}
        if missing:
            raise RuntimeError(f"{self.family} {self.weight}: 字形がない {sorted(missing)}")
        return self

    def face(self) -> str:
        return (f"@font-face{{font-family:'{self.alias}';font-weight:{self.weight};"
                f"src:url(data:font/woff2;base64,{self.b64}) format('woff2');}}")

    def adv(self, c: str) -> float:
        g = self.cmap.get(ord(c))
        return self.tt["hmtx"][g][0] / self.upm if g else 0.0


def width(text: str, fonts: list, size: float, ls: float = 0.0) -> float:
    """フォールバック順に字形を探して幅を測る（ls は em 単位の字間）"""
    total = 0.0
    for c in text:
        f = next((f for f in fonts if ord(c) in f.cmap), None)
        if f is None:
            raise RuntimeError(f"字形がない: {c!r}")
        total += (f.adv(c) + ls) * size
    return total


def check(fonts_texts):
    """先頭フォントに無い文字が、どれかのフォールバックで描けることを確かめる"""
    for fonts, text in fonts_texts:
        for c in set(text):
            if not c.isspace() and not any(ord(c) in f.cmap for f in fonts):
                raise RuntimeError(f"どのフォントにも無い文字: {c!r}")


def wrap(text: str, fonts, size: float, max_w: float) -> list[str]:
    """英文は単語単位、和文は1文字単位で折り返す"""
    tokens = re.findall(r"[A-Za-z0-9.,()–\-]+ ?|.", text)
    lines, cur = [], ""
    for t in tokens:
        if cur and width((cur + t).rstrip(), fonts, size) > max_w:
            lines.append(cur.rstrip())
            cur = t.lstrip()
        else:
            cur += t
    lines.append(cur.rstrip())
    return lines


def svg_open(w, h, label, faces, css):
    return (f'<svg width="{w}" height="{h}" viewBox="0 0 {w} {h}" xmlns="http://www.w3.org/2000/svg" '
            f'role="img" aria-label="{escape(label)}">\n<style>{"".join(faces)}{css}</style>\n')


# ---------------------------------------------------------------- 内容
HANDLE = "ryotaroharada.com"
NAME = "あるけみー"
REAL_JA = "原田 涼太郎"
REAL_EN = "Ryotaro Harada"
COMMAND = "uvx alchemy1115"

LINKS = [
    ("web", "ryotaroharada.com"),
    ("qiita", "Qiita"),
    ("speakerdeck", "Speaker Deck"),
    ("x", "X"),
    ("facebook", "Facebook"),
    ("linkedin", "LinkedIn"),
]

# (ファイル名, 色, 見出し, [(資格名, 補足)])。2枚ずつ横に並べるので、並べる2枚は高さを揃える
CERT_ROWS = [
    [
        ("aws", "AWS", [("Japan All AWS Certifications Engineers", "2024〜2026 年"),
                        ("AWS Community Builder since 2026", "Serverless")]),
        ("scrum", "スクラム", [("Registered Scrum Master", "Scrum Inc."),
                               ("Registered Product Owner", "Scrum Inc.")]),
    ],
    [
        ("ipa", "情報処理技術者試験・情報処理安全確保支援士", [
            ("情報処理安全確保支援士", None), ("ネットワークスペシャリスト試験", None),
            ("応用情報技術者試験", None), ("基本情報技術者試験", None),
            ("情報セキュリティマネジメント試験", None)]),
        ("ai", "AI", [("Claude Certified Architect – Professional", None),
                      ("Claude Certified Developer – Foundations", None),
                      ("Claude Certified Associate – Foundations", None),
                      ("G検定（JDLA Deep Learning for GENERAL）", None)]),
    ],
    [
        ("tel", "電気通信", [("電気通信主任技術者（伝送交換）", None)]),
        ("prog", "プログラミング", [("Oracle Certified Java Programmer, Gold SE 11", None)]),
    ],
]


# ---------------------------------------------------------------- ヘッダー
def header():
    mp2 = Font("M PLUS 2", 700, "MP2").load(NAME + REAL_JA)
    inter = Font("Inter", 500, "Inter").load(HANDLE + REAL_EN)
    W, H = 640, 236  # 854 にするとモバイルで本名が 10px 前後まで縮むので、名前が収まる幅に抑える
    real_w = width(REAL_JA, [mp2], 30)
    for theme, t in THEMES.items():
        dots = ""
        if t["dots"]:
            dots = (f'<defs><pattern id="d" width="24" height="24" patternUnits="userSpaceOnUse">'
                    f'<circle cx="12" cy="12" r="1.2" fill="{t["dots"]}"/></pattern></defs>'
                    f'<rect width="{W}" height="{H}" fill="url(#d)"/>\n')
        css = (
            # 光は transform だけで動かす（サイトの body::before / ::after と同じ周期）
            ".g{transform-box:fill-box;transform-origin:center}"
            ".gb{animation:gb 9s ease-in-out infinite alternate}"
            ".gl{animation:gl 12s ease-in-out infinite alternate}"
            "@keyframes gb{to{transform:translate(6%,8%) scale(1.12)}}"
            "@keyframes gl{to{transform:translate(-7%,-6%) scale(1.15);opacity:.75}}"
            # 名前はフェードインさせない。アニメーションを止めて1枚目だけ描く表示環境でも名前が消えないようにするため
            "@media (prefers-reduced-motion:reduce){.gb,.gl{animation:none}}"
        )
        svg = svg_open(W, H, f"{NAME}（{REAL_JA} / {REAL_EN}）", [mp2.face(), inter.face()], css)
        svg += f"""<defs>
  <radialGradient id="rb"><stop offset="0" stop-color="{t['glow_blue']}"/><stop offset="1" stop-color="{t['glow_blue']}" stop-opacity="0"/></radialGradient>
  <radialGradient id="rl"><stop offset="0" stop-color="{t['glow_lavender']}"/><stop offset="1" stop-color="{t['glow_lavender']}" stop-opacity="0"/></radialGradient>
  <linearGradient id="fx" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset=".12" stop-color="#fff"/><stop offset=".6" stop-color="#fff"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>
  <linearGradient id="fy" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset=".2" stop-color="#fff"/><stop offset=".6" stop-color="#fff"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>
  <mask id="mx"><rect width="{W}" height="{H}" fill="url(#fx)"/></mask>
  <mask id="my"><rect width="{W}" height="{H}" fill="url(#fy)"/></mask>
</defs>
<!-- 光と点は四辺の端で消す（画像の縁で切れて四角く見えないように） -->
<g mask="url(#mx)"><g mask="url(#my)">
{dots}<ellipse class="g gb" cx="150" cy="80" rx="360" ry="150" fill="url(#rb)"/>
<ellipse class="g gl" cx="400" cy="190" rx="320" ry="110" fill="url(#rl)"/>
</g></g>
<g>
  <text x="4" y="34" font-family="Inter" font-weight="500" font-size="18" fill="{t['muted']}">{HANDLE}</text>
  <text x="0" y="150" font-family="MP2" font-weight="700" font-size="112" letter-spacing="-3.4" fill="{t['ink']}">{NAME}</text>
  <text x="4" y="208" font-family="MP2" font-weight="700" font-size="30" fill="{t['ink']}">{REAL_JA}</text>
  <text x="{4 + real_w + 14:.1f}" y="208" font-family="Inter" font-weight="500" font-size="22" fill="{t['muted']}">{REAL_EN}</text>
</g>
</svg>
"""
        (OUT / f"header-{theme}.svg").write_text(svg)


# ---------------------------------------------------------------- ターミナル（両テーマ共通）
def terminal():
    code = Font("M PLUS 1 Code", 500, "Code").load("$ " + COMMAND)
    size = 18
    cw = code.adv("u") * size  # 等幅
    W, bar, H = 448, 32, 92
    x0 = 20
    cmd_x = x0 + 2 * cw
    typed_w = len(COMMAND) * cw
    y = bar + 38
    n = len(COMMAND)
    css = (
        # 隠し板とカーソルを1文字ずつ右へずらして打ち込みを見せる（サイトの terminal.js と同じ 90ms/文字）
        f".cv{{animation:mv {n * 0.09:.2f}s steps({n}) .5s both}}"
        f".cr{{transform:translateX({typed_w:.2f}px);animation:mv {n * 0.09:.2f}s steps({n}) .5s both}}"
        f"@keyframes mv{{from{{transform:translateX(0)}}to{{transform:translateX({typed_w:.2f}px)}}}}"
        ".bk{animation:bk 1s steps(1) infinite}@keyframes bk{50%{opacity:0}}"
        "@media (prefers-reduced-motion:reduce){.cv{display:none}.cr{animation:none}.bk{animation:none}}"
    )
    svg = svg_open(W, H, f"$ {COMMAND}", [code.face()], css)
    svg += f"""<defs><clipPath id="c"><rect width="{W}" height="{H}" rx="10"/></clipPath></defs>
<g clip-path="url(#c)">
  <rect width="{W}" height="{H}" fill="#1d2433"/>
  <rect width="{W}" height="{bar}" fill="#2a3244"/>
  <circle cx="18" cy="16" r="5.6" fill="#ff5f57"/><circle cx="36" cy="16" r="5.6" fill="#febc2e"/><circle cx="54" cy="16" r="5.6" fill="#28c840"/>
  <text x="{x0}" y="{y}" font-family="Code, ui-monospace, monospace" font-weight="500" font-size="{size}" xml:space="preserve"><tspan fill="#7ee0a3">$ </tspan><tspan fill="#e6ebf5">{COMMAND}</tspan></text>
  <rect class="cv" x="{cmd_x:.2f}" y="{bar + 8}" width="{typed_w + cw + 4:.2f}" height="{H - bar - 16}" fill="#1d2433"/>
  <g class="cr"><rect class="bk" x="{cmd_x + 2:.2f}" y="{y - size * 0.9:.2f}" width="{size * 0.55:.2f}" height="{size * 1.1:.2f}" fill="#e6ebf5"/></g>
</g>
</svg>
"""
    (OUT / "terminal.svg").write_text(svg)


# ---------------------------------------------------------------- リンクのピル
def pills():
    inter = Font("Inter", 500, "Inter").load("".join(label for _, label in LINKS))
    size, padx, H = 14, 16, 34
    for key, label in LINKS:
        w = round(width(label, [inter], size) + padx * 2)
        for theme, t in THEMES.items():
            svg = svg_open(w, H, label, [inter.face()], "")
            svg += (f'<rect x=".5" y=".5" width="{w - 1}" height="{H - 1}" rx="{(H - 1) / 2}" '
                    f'fill="{t["surface"]}" stroke="{t["line"]}"/>\n'
                    f'<text x="{w / 2}" y="22" text-anchor="middle" font-family="Inter" font-weight="500" '
                    f'font-size="{size}" fill="{t["ink"]}">{escape(label)}</text>\n</svg>\n')
            (OUT / f"link-{key}-{theme}.svg").write_text(svg)


# ---------------------------------------------------------------- 資格カード
def certs():
    W = 416  # 2枚と画像間の空白が、GitHub の README 欄（約 850px）に収まる幅
    pad, bar = 20, 4
    inner = W - bar - pad * 2
    name_sz, sub_sz, head_sz = 16, 14, 14
    name_lh, sub_lh = 24, 21

    for row in CERT_ROWS:
        cards = []
        for key, head, items in row:
            names = "".join(n for n, _ in items)
            subs = "".join(s or "" for _, s in items)
            f_name = [Font("Inter", 700, "InterB").load(names, latin_only=True), Font("M PLUS 2", 700, "MP2B").load(names + head)]
            f_sub = [Font("Inter", 500, "Inter").load(subs, latin_only=True), Font("M PLUS 2", 400, "MP2").load(subs)] if subs else []
            check([(f_name, names + head), (f_sub, subs)])
            # 行を組む（サイトの li と同じく、上下 12px の余白と 1px の区切り線）
            y = pad + head_sz + 2
            parts = [("head", head, pad + head_sz)]
            for i, (n, s) in enumerate(items):
                if i:
                    y += 12
                    parts.append(("rule", None, y))
                y += 12
                for line in wrap(n, f_name, name_sz, inner):
                    y += name_lh
                    parts.append(("name", line, y - 6))
                if s:
                    y += sub_lh
                    parts.append(("sub", s, y - 5))
            cards.append((key, head, items, f_name, f_sub, parts, y + pad - 4))
        H = max(c[-1] for c in cards)
        for key, head, items, f_name, f_sub, parts, _ in cards:
            label = head + "：" + "、".join(n for n, _ in items)
            faces = [f.face() for f in f_name + f_sub]
            for theme, t in THEMES.items():
                svg = svg_open(W, H, label, faces, "")
                svg += (f'<defs><clipPath id="c"><rect width="{W}" height="{H}" rx="6"/></clipPath></defs>\n'
                        f'<g clip-path="url(#c)">\n'
                        f'<rect x=".5" y=".5" width="{W - 1}" height="{H - 1}" rx="6" fill="{t["surface"]}" stroke="{t["line"]}"/>\n'
                        f'<rect width="{bar}" height="{H}" fill="{GROUP_COLORS[key]}"/>\n</g>\n')
                x = bar + pad
                for kind, text, yy in parts:
                    if kind == "head":
                        svg += (f'<text x="{x}" y="{yy}" font-family="MP2B" font-weight="700" font-size="{head_sz}" '
                                f'fill="{t["muted"]}">{escape(text)}</text>\n')
                    elif kind == "rule":
                        svg += f'<rect x="{x}" y="{yy}" width="{inner}" height="1" fill="{t["line"]}"/>\n'
                    elif kind == "name":
                        svg += (f'<text x="{x}" y="{yy}" font-family="InterB, MP2B" font-weight="700" font-size="{name_sz}" '
                                f'fill="{t["ink"]}">{escape(text)}</text>\n')
                    else:
                        svg += (f'<text x="{x}" y="{yy}" font-family="Inter, MP2" font-weight="500" font-size="{sub_sz}" '
                                f'fill="{t["muted"]}">{escape(text)}</text>\n')
                svg += "</svg>\n"
                (OUT / f"cert-{key}-{theme}.svg").write_text(svg)


header()
terminal()
pills()
certs()
for f in sorted(OUT.iterdir()):
    print(f"{f.name}: {f.stat().st_size:,} bytes")

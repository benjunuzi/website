#!/usr/bin/env python3
"""Build Ben's Arcade's original profile-picture illustrations.

The SVG files are temporary drawing sources. The website ships the 512px PNGs
in assets/profile-pictures/.
"""

from html import escape
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "assets" / "profile-pictures"
TMP = ROOT / "tmp" / "profile-picture-render"


DEFS = """
<defs>
  <filter id="shadow" x="-40%" y="-40%" width="180%" height="180%">
    <feDropShadow dx="0" dy="14" stdDeviation="12" flood-color="#001820" flood-opacity=".42"/>
  </filter>
  <filter id="glow" x="-80%" y="-80%" width="260%" height="260%">
    <feGaussianBlur stdDeviation="10" result="b"/>
    <feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge>
  </filter>
  <filter id="soft" x="-50%" y="-50%" width="200%" height="200%">
    <feGaussianBlur stdDeviation="24"/>
  </filter>
  <pattern id="grid" width="48" height="48" patternUnits="userSpaceOnUse">
    <path d="M48 0H0V48" fill="none" stroke="#fff" stroke-opacity=".075" stroke-width="2"/>
  </pattern>
  <radialGradient id="shine" cx="28%" cy="18%" r="72%">
    <stop offset="0" stop-color="#fff" stop-opacity=".32"/>
    <stop offset=".45" stop-color="#fff" stop-opacity=".04"/>
    <stop offset="1" stop-color="#00151d" stop-opacity=".26"/>
  </radialGradient>
</defs>
"""


def frame(body: str, defs: str = "") -> str:
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="512" height="512" viewBox="0 0 512 512">
{DEFS}
{defs}
{body}
<rect width="512" height="512" rx="92" fill="url(#shine)" pointer-events="none"/>
</svg>"""


def radial(name: str, colors: list[tuple[str, str]], cx: str = "44%", cy: str = "34%", r: str = "78%") -> str:
    stops = "".join(f'<stop offset="{pos}" stop-color="{color}"/>' for pos, color in colors)
    return f'<radialGradient id="{name}" cx="{cx}" cy="{cy}" r="{r}">{stops}</radialGradient>'


def linear(name: str, colors: list[tuple[str, str]], x1="0", y1="0", x2="1", y2="1") -> str:
    stops = "".join(f'<stop offset="{pos}" stop-color="{color}"/>' for pos, color in colors)
    return f'<linearGradient id="{name}" x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}">{stops}</linearGradient>'


def star(x: int, y: int, size: int, color: str, opacity: float = 1) -> str:
    s = size
    return (
        f'<path d="M{x} {y-s} L{x+s*.27:.1f} {y-s*.27:.1f} L{x+s} {y} '
        f'L{x+s*.27:.1f} {y+s*.27:.1f} L{x} {y+s} L{x-s*.27:.1f} {y+s*.27:.1f} '
        f'L{x-s} {y} L{x-s*.27:.1f} {y-s*.27:.1f}Z" fill="{color}" opacity="{opacity}"/>'
    )


def golden_goal() -> str:
    defs = radial("bg", [("0", "#79ffd7"), (".52", "#09a991"), ("1", "#033d4c")]) + linear(
        "ball", [("0", "#fffdf0"), (".55", "#ffe47a"), ("1", "#f4a91d")]
    )
    pent = "0,-1 .951,-.309 .588,.809 -.588,.809 -.951,-.309"
    panels = ""
    for angle in (0, 72, 144, 216, 288):
        panels += (
            f'<polygon points="{pent}" transform="translate(260 279) rotate({angle}) translate(0 -78) scale(24)" '
            'fill="#073f4c" stroke="#ffd24d" stroke-width=".32" stroke-linejoin="round"/>'
        )
    net = "".join(
        f'<path d="M{x} 104 Q{x-22} 214 {x-58} 326" fill="none" stroke="#d9fff4" stroke-width="4" opacity=".34"/>'
        for x in range(420, 561, 36)
    ) + "".join(
        f'<path d="M398 {y} Q470 {y-12} 540 {y+6}" fill="none" stroke="#d9fff4" stroke-width="4" opacity=".34"/>'
        for y in range(128, 330, 38)
    )
    body = f"""
    <rect width="512" height="512" fill="url(#bg)"/>
    <path d="M0 362 Q256 288 512 362V512H0Z" fill="#086d68" opacity=".68"/>
    <path d="M0 390 Q256 318 512 390" fill="none" stroke="#b6ffe9" stroke-width="7" opacity=".26"/>
    <path d="M256 336V512M92 346L-20 512M420 346L532 512" fill="none" stroke="#d9fff4" stroke-width="6" opacity=".18"/>
    <g opacity=".55">{net}</g>
    <circle cx="132" cy="180" r="68" fill="#032e40" opacity=".25" filter="url(#soft)"/>
    <g filter="url(#shadow)">
      <circle cx="260" cy="279" r="112" fill="url(#ball)" stroke="#073f4c" stroke-width="13"/>
      <g>
        <polygon points="{pent}" transform="translate(260 279) scale(39)" fill="#073f4c" stroke="#ffd24d" stroke-width=".36" stroke-linejoin="round"/>
        {panels}
        <path d="M166 241A104 104 0 0 1 286 180" fill="none" stroke="#fff" stroke-width="15" stroke-linecap="round" opacity=".66"/>
      </g>
    </g>
    <g fill="none" stroke="#fff" stroke-width="13" stroke-linecap="round" opacity=".52">
      <path d="M48 258L112 239"/><path d="M61 296L126 277"/><path d="M72 333L119 320"/>
    </g>
    {star(131, 108, 20, "#ffe469")}{star(403, 98, 15, "#fff")}{star(392, 339, 18, "#ffe469")}
    """
    return frame(body, defs)


def arcade_bot() -> str:
    defs = radial("bg", [("0", "#7d71ff"), (".55", "#3b35c8"), ("1", "#15184f")]) + linear(
        "metal", [("0", "#f4fffc"), (".45", "#a7f5e9"), ("1", "#4fc9c4")]
    )
    body = f"""
    <rect width="512" height="512" fill="url(#bg)"/>
    <rect width="512" height="512" fill="url(#grid)"/>
    <circle cx="110" cy="102" r="82" fill="#ff8fdf" opacity=".3" filter="url(#soft)"/>
    <circle cx="408" cy="384" r="96" fill="#28ffd0" opacity=".28" filter="url(#soft)"/>
    <g filter="url(#shadow)">
      <path d="M96 188H418" stroke="#161a66" stroke-width="38" stroke-linecap="round"/>
      <rect x="63" y="146" width="54" height="92" rx="26" fill="#ff78c8" stroke="#161a66" stroke-width="12"/>
      <rect x="395" y="146" width="54" height="92" rx="26" fill="#ff78c8" stroke="#161a66" stroke-width="12"/>
      <path d="M256 148V91" stroke="#161a66" stroke-width="16" stroke-linecap="round"/>
      {star(256, 75, 31, "#ffe66d")}
      <circle cx="256" cy="83" r="13" fill="#161a66"/>
      <rect x="112" y="128" width="288" height="274" rx="88" fill="#182261" opacity=".35" transform="translate(0 13)"/>
      <rect x="112" y="128" width="288" height="274" rx="88" fill="url(#metal)" stroke="#182261" stroke-width="14"/>
      <rect x="150" y="180" width="212" height="119" rx="48" fill="#122056" stroke="#182261" stroke-width="12"/>
      <path d="M176 209H234" stroke="#fff" stroke-width="10" stroke-linecap="round" opacity=".2"/>
      <g filter="url(#glow)">
        <rect x="184" y="222" width="45" height="55" rx="20" fill="#63ffd7"/>
        <rect x="283" y="222" width="45" height="55" rx="20" fill="#63ffd7"/>
      </g>
      <rect x="204" y="230" width="10" height="23" rx="5" fill="#fff" opacity=".72"/>
      <rect x="303" y="230" width="10" height="23" rx="5" fill="#fff" opacity=".72"/>
      <path d="M215 327Q256 354 297 327" fill="none" stroke="#123351" stroke-width="13" stroke-linecap="round"/>
      <circle cx="157" cy="336" r="12" fill="#ff6bbf"/>
      <circle cx="355" cy="336" r="12" fill="#ffe36a"/>
    </g>
    {star(86, 321, 17, "#65ffe0")}{star(433, 105, 19, "#ffe36a")}{star(454, 289, 12, "#ff8fdf")}
    """
    return frame(body, defs)


def cosmic_cat() -> str:
    defs = radial("bg", [("0", "#7548de"), (".5", "#372077"), ("1", "#11133e")]) + linear(
        "fur", [("0", "#7168e8"), (".55", "#39307f"), ("1", "#211e56")]
    ) + linear("eye", [("0", "#baffef"), ("1", "#20d9b1")])
    stars = "".join(star(x, y, s, c, o) for x, y, s, c, o in [
        (68, 107, 10, "#fff", .85), (418, 120, 14, "#ffe777", .95), (91, 397, 13, "#76f8e4", .9),
        (422, 363, 9, "#fff", .8), (150, 65, 7, "#ff9bd6", .85), (361, 218, 7, "#fff", .65),
    ])
    body = f"""
    <rect width="512" height="512" fill="url(#bg)"/>
    <circle cx="419" cy="96" r="67" fill="#ff68bd" opacity=".36" filter="url(#soft)"/>
    <ellipse cx="421" cy="100" rx="68" ry="23" fill="none" stroke="#ffd76c" stroke-width="12" opacity=".78" transform="rotate(-18 421 100)"/>
    {stars}
    <circle cx="256" cy="278" r="187" fill="#b8fff1" fill-opacity=".08" stroke="#b8fff1" stroke-opacity=".5" stroke-width="12"/>
    <g filter="url(#shadow)">
      <path d="M131 214L119 71L226 150Z" fill="url(#fur)" stroke="#171647" stroke-width="13" stroke-linejoin="round"/>
      <path d="M381 214L393 71L286 150Z" fill="url(#fur)" stroke="#171647" stroke-width="13" stroke-linejoin="round"/>
      <path d="M143 142L138 93L189 139Z" fill="#ff8fcf"/>
      <path d="M369 142L374 93L323 139Z" fill="#ff8fcf"/>
      <path d="M112 295C112 185 178 130 256 130S400 185 400 295 347 427 256 427 112 405 112 295Z" fill="url(#fur)" stroke="#171647" stroke-width="14"/>
      <path d="M153 245Q191 200 224 245Q190 284 153 245Z" fill="url(#eye)" stroke="#171647" stroke-width="10"/>
      <path d="M359 245Q321 200 288 245Q322 284 359 245Z" fill="url(#eye)" stroke="#171647" stroke-width="10"/>
      <ellipse cx="194" cy="244" rx="12" ry="27" fill="#102046"/>
      <ellipse cx="318" cy="244" rx="12" ry="27" fill="#102046"/>
      <circle cx="186" cy="234" r="6" fill="#fff"/><circle cx="310" cy="234" r="6" fill="#fff"/>
      <path d="M235 309Q256 297 277 309L256 331Z" fill="#ff85c7" stroke="#171647" stroke-width="8" stroke-linejoin="round"/>
      <path d="M256 331Q256 358 228 362M256 331Q256 358 284 362" fill="none" stroke="#171647" stroke-width="9" stroke-linecap="round"/>
      <path d="M132 308L68 294M137 333L78 345M380 308L444 294M375 333L434 345" stroke="#d9fff9" stroke-width="8" stroke-linecap="round"/>
    </g>
    <path d="M118 249Q111 232 132 198" fill="none" stroke="#fff" stroke-width="11" stroke-linecap="round" opacity=".58"/>
    """
    return frame(body, defs)


def pixel_dragon() -> str:
    defs = linear("bg", [("0", "#25114d"), (".52", "#5a1975"), ("1", "#ff3e86")])
    rows = [
        "...YY......YY...",
        "..YYYY....YYYY..",
        "..YGGGGGGGGGGY..",
        ".GGGGGGGGGGGGGG.",
        ".GGGGGGGGGGGGGG.",
        ".GGKKKGGGGKKKGG.",
        ".GGKWKGGGGKWKGG.",
        ".GGKKKGGGGKKKGG.",
        ".GGGGGGGGGGGGGG.",
        ".GGGGGKKKKGGGGG.",
        ".GGGGKMRRMKGGGG.",
        ".GGGGGKRRKGGGGG.",
        "..GGGGKKKKGGGG..",
        "...GGGGGGGGGG...",
        ".....KKKKKK.....",
        "................",
    ]
    colors = {"Y": "#ffe56c", "G": "#35e6b1", "D": "#168f8c", "K": "#11234e", "W": "#fff", "R": "#ff5d8f", "M": "#ffcc68"}
    pixels = ""
    for row_i, row in enumerate(rows):
        for col_i, cell in enumerate(row):
            if cell in colors:
                alt = "#66f6c4" if cell == "G" and (row_i + col_i) % 3 == 0 else colors[cell]
                pixels += f'<rect x="{80+col_i*22}" y="{88+row_i*22}" width="22" height="22" fill="{alt}"/>'
    stars = "".join(star(x, y, s, c) for x, y, s, c in [(73, 92, 15, "#ffe56c"), (440, 100, 16, "#6ffff0"), (72, 419, 12, "#fff"), (443, 407, 12, "#ffe56c")])
    body = f"""
    <rect width="512" height="512" fill="url(#bg)"/>
    <path d="M0 0H512L0 512Z" fill="#ff8b5c" opacity=".17"/>
    <rect width="512" height="512" fill="url(#grid)" opacity=".65"/>
    <circle cx="256" cy="258" r="206" fill="#ff4b99" opacity=".26" filter="url(#soft)"/>
    <g filter="url(#shadow)">{pixels}</g>
    {stars}
    <path d="M100 411H412" stroke="#fff" stroke-width="6" stroke-linecap="round" opacity=".25"/>
    """
    return frame(body, defs)


def retro_controller() -> str:
    defs = radial("bg", [("0", "#ffbf55"), (".52", "#ff685a"), ("1", "#a51c69")]) + linear(
        "pad", [("0", "#fff"), (".5", "#f2f0ff"), ("1", "#b9b8e8")]
    )
    rays = ""
    for i in range(16):
        angle = i * 22.5
        rays += f'<polygon points="256,270 418,90 512,125" fill="#fff" opacity="{".12" if i % 2 else ".04"}" transform="rotate({angle} 256 270)"/>'
    body = f"""
    <rect width="512" height="512" fill="url(#bg)"/>
    {rays}
    {star(92, 106, 21, "#fff", .92)}{star(419, 95, 17, "#ffe66c")}{star(421, 405, 19, "#fff", .85)}{star(87, 393, 13, "#ffe66c")}
    <g filter="url(#shadow)" transform="rotate(-7 256 286)">
      <path d="M256 224V116Q256 75 298 75H329" fill="none" stroke="#32225a" stroke-width="20" stroke-linecap="round"/>
      <rect x="54" y="212" width="404" height="210" rx="102" fill="#39215f" opacity=".45" transform="translate(0 18)"/>
      <rect x="54" y="198" width="404" height="214" rx="104" fill="url(#pad)" stroke="#39215f" stroke-width="16"/>
      <path d="M105 286H167M136 255V317" stroke="#30215b" stroke-width="30" stroke-linecap="round"/>
      <circle cx="196" cy="330" r="13" fill="#ffb547" stroke="#30215b" stroke-width="6"/>
      <circle cx="196" cy="272" r="13" fill="#34d9b1" stroke="#30215b" stroke-width="6"/>
      <circle cx="347" cy="236" r="31" fill="#ff5f8e" stroke="#30215b" stroke-width="10"/>
      <circle cx="403" cy="283" r="31" fill="#ffd451" stroke="#30215b" stroke-width="10"/>
      <circle cx="347" cy="329" r="31" fill="#36d7c3" stroke="#30215b" stroke-width="10"/>
      <circle cx="291" cy="283" r="31" fill="#6c7cff" stroke="#30215b" stroke-width="10"/>
      <circle cx="335" cy="225" r="9" fill="#fff" opacity=".55"/>
      <rect x="218" y="266" width="24" height="46" rx="12" fill="#8b8aa8"/>
      <rect x="260" y="266" width="24" height="46" rx="12" fill="#8b8aa8"/>
    </g>
    """
    return frame(body, defs)


def rocket_kid() -> str:
    defs = radial("bg", [("0", "#4d8fff"), (".5", "#26318c"), ("1", "#111342")]) + linear(
        "ship", [("0", "#fff"), (".55", "#d8f4ff"), ("1", "#7db7d8")]
    ) + linear("flame", [("0", "#fff3a3"), (".45", "#ffb037"), ("1", "#ff4e64")], "0", "0", "0", "1")
    stars = "".join(star(x, y, s, c, o) for x, y, s, c, o in [
        (71, 110, 13, "#fff", .9), (423, 98, 17, "#ffe471", .95), (88, 397, 17, "#69f6e4", .86),
        (429, 399, 11, "#fff", .8), (374, 193, 8, "#ff9bd6", .9), (138, 66, 7, "#fff", .75),
    ])
    body = f"""
    <rect width="512" height="512" fill="url(#bg)"/>
    <circle cx="406" cy="393" r="111" fill="#ff65c8" opacity=".27" filter="url(#soft)"/>
    {stars}
    <g transform="rotate(28 256 264)" filter="url(#shadow)">
      <path d="M174 347L119 421L200 406Z" fill="#ff5c74" stroke="#142055" stroke-width="13" stroke-linejoin="round"/>
      <path d="M338 347L393 421L312 406Z" fill="#ff5c74" stroke="#142055" stroke-width="13" stroke-linejoin="round"/>
      <path d="M195 367Q256 459 317 367Q301 411 256 430Q211 411 195 367Z" fill="url(#flame)" stroke="#142055" stroke-width="12"/>
      <path d="M256 81C332 130 345 265 316 374Q256 421 196 374C167 265 180 130 256 81Z" fill="url(#ship)" stroke="#142055" stroke-width="15"/>
      <path d="M256 81C291 102 315 127 328 154L268 154Z" fill="#ff615f" stroke="#142055" stroke-width="13" stroke-linejoin="round"/>
      <circle cx="256" cy="231" r="55" fill="#1b286d" stroke="#142055" stroke-width="13"/>
      <circle cx="256" cy="231" r="36" fill="#59f1d1" stroke="#d9fffa" stroke-width="9"/>
      <path d="M236 218Q249 207 265 217" fill="none" stroke="#fff" stroke-width="8" stroke-linecap="round" opacity=".75"/>
      <path d="M222 342Q256 360 290 342" fill="none" stroke="#3b82b8" stroke-width="10" stroke-linecap="round"/>
      <path d="M221 165Q212 191 211 213" fill="none" stroke="#fff" stroke-width="10" stroke-linecap="round" opacity=".72"/>
    </g>
    <g fill="none" stroke="#fff" stroke-linecap="round" opacity=".48">
      <path d="M73 273L137 235" stroke-width="12"/><path d="M91 319L146 287" stroke-width="8"/>
    </g>
    """
    return frame(body, defs)


def neon_ninja() -> str:
    defs = radial("bg", [("0", "#ac4aff"), (".48", "#4b268e"), ("1", "#151337")]) + linear(
        "hood", [("0", "#33406f"), (".5", "#1b234f"), ("1", "#101631")]
    )
    skyline = ""
    for x, y, w, h in [(0, 333, 78, 179), (63, 371, 83, 141), (135, 315, 67, 197), (319, 352, 75, 160), (383, 302, 82, 210), (452, 362, 60, 150)]:
        skyline += f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="#14143d" stroke="#ff5fd2" stroke-width="4"/>'
        for wy in range(y + 24, 490, 38):
            for wx in range(x + 17, x + w - 10, 26):
                skyline += f'<rect x="{wx}" y="{wy}" width="8" height="12" fill="#74ffe3" opacity=".62"/>'
    body = f"""
    <rect width="512" height="512" fill="url(#bg)"/>
    <circle cx="91" cy="111" r="72" fill="#ff52b8" opacity=".32" filter="url(#soft)"/>
    <circle cx="425" cy="140" r="77" fill="#43ffe0" opacity=".25" filter="url(#soft)"/>
    {star(92, 107, 16, "#ffe56b")}{star(425, 126, 13, "#fff")}
    {skyline}
    <g filter="url(#shadow)">
      <path d="M102 261L62 161L145 206Z" fill="#ff66c6" stroke="#121534" stroke-width="12" stroke-linejoin="round"/>
      <path d="M410 261L450 161L367 206Z" fill="#ff66c6" stroke="#121534" stroke-width="12" stroke-linejoin="round"/>
      <circle cx="256" cy="283" r="158" fill="url(#hood)" stroke="#10142f" stroke-width="16"/>
      <path d="M126 273Q256 213 386 273V329Q256 273 126 329Z" fill="#6cffe0" stroke="#10142f" stroke-width="13"/>
      <path d="M114 275Q256 213 398 275" fill="none" stroke="#fff" stroke-width="9" opacity=".45"/>
      <rect x="163" y="267" width="186" height="78" rx="34" fill="#f6c4a2" stroke="#10142f" stroke-width="13"/>
      <path d="M180 308Q207 294 232 308" fill="none" stroke="#182045" stroke-width="12" stroke-linecap="round"/>
      <path d="M280 308Q305 294 332 308" fill="none" stroke="#182045" stroke-width="12" stroke-linecap="round"/>
      <path d="M222 371Q256 390 290 371" fill="none" stroke="#10142f" stroke-width="11" stroke-linecap="round"/>
      <path d="M388 272L470 227L441 302L468 337L402 308Z" fill="#6cffe0" stroke="#10142f" stroke-width="11" stroke-linejoin="round"/>
      <path d="M327 276Q291 254 249 265" fill="none" stroke="#3bc9b5" stroke-width="9" stroke-linecap="round"/>
    </g>
    <g fill="#fff" filter="url(#glow)">
      <circle cx="98" cy="207" r="6"/><circle cx="440" cy="364" r="5"/><circle cx="73" cy="351" r="5"/>
    </g>
    """
    return frame(body, defs)


def champion_crown() -> str:
    defs = radial("bg", [("0", "#41efc0"), (".48", "#078b83"), ("1", "#043b4e")]) + linear(
        "gold", [("0", "#fff3a0"), (".42", "#ffc938"), ("1", "#f28a19")]
    )
    rays = "".join(
        f'<polygon points="256,264 410,28 512,63" fill="#fff" opacity="{".14" if i % 2 else ".05"}" transform="rotate({i * 22.5} 256 264)"/>'
        for i in range(16)
    )
    body = f"""
    <rect width="512" height="512" fill="url(#bg)"/>
    {rays}
    <circle cx="256" cy="253" r="171" fill="#00283c" opacity=".29" filter="url(#soft)"/>
    {star(89, 104, 19, "#ffe36b")}{star(426, 99, 15, "#fff")}{star(427, 408, 19, "#ffe36b")}{star(85, 405, 14, "#fff")}
    <g filter="url(#shadow)">
      <path d="M104 352L89 176L189 250L256 116L323 250L423 176L408 352Z" fill="url(#gold)" stroke="#053f4d" stroke-width="17" stroke-linejoin="round"/>
      <circle cx="89" cy="176" r="24" fill="#ffe878" stroke="#053f4d" stroke-width="14"/>
      <circle cx="256" cy="116" r="27" fill="#ffe878" stroke="#053f4d" stroke-width="14"/>
      <circle cx="423" cy="176" r="24" fill="#ffe878" stroke="#053f4d" stroke-width="14"/>
      <rect x="106" y="326" width="300" height="88" rx="34" fill="url(#gold)" stroke="#053f4d" stroke-width="17"/>
      <path d="M139 364H373" stroke="#fff6b1" stroke-width="11" stroke-linecap="round" opacity=".65"/>
      <circle cx="188" cy="367" r="22" fill="#ff5b92" stroke="#053f4d" stroke-width="11"/>
      <circle cx="256" cy="367" r="26" fill="#54ffe0" stroke="#053f4d" stroke-width="11"/>
      <circle cx="324" cy="367" r="22" fill="#667bff" stroke="#053f4d" stroke-width="11"/>
      <circle cx="181" cy="360" r="6" fill="#fff" opacity=".7"/>
      <circle cx="248" cy="359" r="7" fill="#fff" opacity=".7"/>
      <circle cx="317" cy="360" r="6" fill="#fff" opacity=".7"/>
      <path d="M136 251L151 303" stroke="#fff" stroke-width="11" stroke-linecap="round" opacity=".52"/>
    </g>
    <g fill="#fff" opacity=".88">
      <rect x="73" y="244" width="15" height="15" rx="3" transform="rotate(20 80 251)"/>
      <rect x="427" y="232" width="14" height="14" rx="3" transform="rotate(-20 434 239)"/>
      <circle cx="349" cy="91" r="7"/><circle cx="164" cy="101" r="7"/>
    </g>
    """
    return frame(body, defs)


def turbo_racer() -> str:
    defs = radial("bg", [("0", "#ffd055"), (".42", "#ff6a3d"), ("1", "#b21445")]) + linear(
        "helmet", [("0", "#fff"), (".48", "#f6f1ed"), ("1", "#b8c3da")]
    )
    body = f"""
    <rect width="512" height="512" fill="url(#bg)"/>
    <g opacity=".36">
      <path d="M-30 118L520 20" stroke="#fff" stroke-width="20"/><path d="M-20 170L520 72" stroke="#ffe66d" stroke-width="11"/>
      <path d="M-20 430L520 332" stroke="#fff" stroke-width="20"/><path d="M-20 478L520 380" stroke="#ffe66d" stroke-width="11"/>
    </g>
    <g filter="url(#shadow)">
      <path d="M95 301C82 167 165 81 268 82C370 83 439 175 423 314L403 412Q256 469 109 412Z" fill="url(#helmet)" stroke="#17224b" stroke-width="17"/>
      <path d="M100 286Q255 205 421 294L409 368Q257 287 108 369Z" fill="#15244f" stroke="#17224b" stroke-width="14"/>
      <path d="M114 289Q254 219 408 297L402 332Q256 257 116 330Z" fill="#39e6cf"/>
      <path d="M124 296Q255 233 397 303" fill="none" stroke="#fff" stroke-width="10" stroke-linecap="round" opacity=".66"/>
      <path d="M256 83Q223 126 208 190" fill="none" stroke="#ff4e69" stroke-width="28" stroke-linecap="round"/>
      <path d="M276 86Q313 123 329 183" fill="none" stroke="#536bff" stroke-width="24" stroke-linecap="round"/>
      <path d="M164 110Q147 132 137 165" fill="none" stroke="#fff" stroke-width="12" stroke-linecap="round" opacity=".65"/>
      <path d="M152 392Q256 425 361 390" fill="none" stroke="#17224b" stroke-width="13" stroke-linecap="round"/>
      {star(257, 370, 22, "#ffc83f")}
      <circle cx="113" cy="348" r="22" fill="#273465" stroke="#17224b" stroke-width="11"/>
      <circle cx="405" cy="357" r="22" fill="#273465" stroke="#17224b" stroke-width="11"/>
    </g>
    {star(77, 99, 15, "#fff")}{star(438, 106, 18, "#ffe66d")}{star(438, 425, 14, "#fff")}
    """
    return frame(body, defs)


def pizza_pal() -> str:
    defs = radial("bg", [("0", "#fff171"), (".55", "#ff9b4a"), ("1", "#f34b70")]) + linear(
        "cheese", [("0", "#fff08a"), (".56", "#ffd247"), ("1", "#ff9d24")]
    ) + linear("crust", [("0", "#e99542"), ("1", "#9c4e26")])
    rays = "".join(
        f'<polygon points="256,258 426,44 512,86" fill="#fff" opacity="{".16" if i % 2 else ".04"}" transform="rotate({i * 30} 256 258)"/>'
        for i in range(12)
    )
    body = f"""
    <rect width="512" height="512" fill="url(#bg)"/>
    {rays}
    {star(85, 108, 20, "#fff", .9)}{star(426, 99, 16, "#ffe758")}{star(422, 411, 15, "#fff", .85)}
    <g filter="url(#shadow)">
      <path d="M256 459Q224 448 122 205Q102 148 145 113Q211 61 267 64Q327 70 386 115Q425 145 402 202L281 449Q269 469 256 459Z" fill="url(#cheese)" stroke="#702b2e" stroke-width="17" stroke-linejoin="round"/>
      <path d="M123 207Q103 149 146 114Q209 64 267 65Q329 72 386 116Q422 145 400 199L364 177Q359 128 267 104Q165 119 147 188Z" fill="url(#crust)" stroke="#702b2e" stroke-width="15" stroke-linejoin="round"/>
      <path d="M170 133Q255 96 338 133" fill="none" stroke="#ffd084" stroke-width="10" stroke-linecap="round" opacity=".62"/>
      <circle cx="170" cy="246" r="31" fill="#ef4457" stroke="#8e2438" stroke-width="11"/>
      <circle cx="342" cy="230" r="30" fill="#ef4457" stroke="#8e2438" stroke-width="11"/>
      <circle cx="244" cy="305" r="34" fill="#ef4457" stroke="#8e2438" stroke-width="11"/>
      <circle cx="162" cy="246" r="8" fill="#fff" opacity=".45"/><circle cx="237" cy="304" r="9" fill="#fff" opacity=".45"/>
      <ellipse cx="211" cy="218" rx="14" ry="22" fill="#34253a"/>
      <ellipse cx="291" cy="218" rx="14" ry="22" fill="#34253a"/>
      <circle cx="207" cy="211" r="5" fill="#fff"/><circle cx="287" cy="211" r="5" fill="#fff"/>
      <path d="M210 358Q248 395 291 348" fill="none" stroke="#702b2e" stroke-width="15" stroke-linecap="round"/>
      <path d="M204 360Q207 379 223 390" fill="none" stroke="#702b2e" stroke-width="12" stroke-linecap="round"/>
      <path d="M295 350Q297 368 282 386" fill="none" stroke="#702b2e" stroke-width="12" stroke-linecap="round"/>
      <path d="M124 314Q99 298 91 273M125 326Q96 335 78 321" fill="none" stroke="#702b2e" stroke-width="9" stroke-linecap="round"/>
    </g>
    <g fill="#43c78d" stroke="#154e46" stroke-width="7">
      <path d="M104 193Q128 163 148 189Q126 213 104 193Z"/><path d="M360 325Q385 297 404 325Q382 348 360 325Z"/>
    </g>
    """
    return frame(body, defs)


def shark_squad() -> str:
    defs = radial("bg", [("0", "#69f8ff"), (".45", "#168dcc"), ("1", "#123476")]) + linear(
        "shark", [("0", "#7ffaf2"), (".48", "#4cbbe8"), ("1", "#3468c9")]
    )
    waves = "".join(
        f'<path d="M-30 {y} Q64 {y-36} 162 {y} T354 {y} T546 {y} V530H-30Z" fill="{c}" opacity="{o}"/>'
        for y, c, o in [(359, "#0d69b0", .42), (411, "#0a589e", .5), (463, "#083c83", .62)]
    )
    body = f"""
    <rect width="512" height="512" fill="url(#bg)"/>
    <circle cx="88" cy="101" r="72" fill="#7dfff0" opacity=".34" filter="url(#soft)"/>
    {star(93, 99, 15, "#fff")}{star(427, 91, 18, "#ffe76a")}
    {waves}
    <g filter="url(#shadow)">
      <path d="M259 84L333 70L300 188Z" fill="#40b9df" stroke="#10265c" stroke-width="15" stroke-linejoin="round"/>
      <path d="M112 454Q118 307 166 202Q206 102 287 93Q395 86 429 223Q451 325 406 458Q327 482 256 481Q181 480 112 454Z" fill="url(#shark)" stroke="#10265c" stroke-width="17" stroke-linejoin="round"/>
      <path d="M119 382Q266 332 425 390L406 458Q327 482 256 481Q181 480 112 454Z" fill="#f0fcff" stroke="#10265c" stroke-width="15" stroke-linejoin="round"/>
      <circle cx="190" cy="230" r="31" fill="#fff" stroke="#10265c" stroke-width="12"/>
      <circle cx="200" cy="232" r="14" fill="#17295d"/><circle cx="194" cy="225" r="5" fill="#fff"/>
      <path d="M166 346Q252 393 359 341" fill="none" stroke="#10265c" stroke-width="15" stroke-linecap="round"/>
      <path d="M200 353L215 379L232 359M245 365L262 393L279 366M293 366L309 389L325 357" fill="#fff" stroke="#10265c" stroke-width="7" stroke-linejoin="round"/>
      <path d="M166 187Q220 185 272 159" fill="none" stroke="#d9ffff" stroke-width="11" stroke-linecap="round" opacity=".62"/>
      <path d="M290 142Q325 130 359 151" fill="none" stroke="#153d76" stroke-width="11" stroke-linecap="round"/>
      <circle cx="146" cy="344" r="18" fill="#ff78bf" opacity=".72"/>
      <path d="M331 352Q419 291 458 362Q406 408 331 352Z" fill="#38d9ce" stroke="#10265c" stroke-width="12"/>
    </g>
    <g fill="#fff" opacity=".64"><circle cx="70" cy="170" r="8"/><circle cx="97" cy="143" r="5"/><circle cx="437" cy="182" r="6"/></g>
    """
    return frame(body, defs)


def pixel_heart() -> str:
    defs = linear("bg", [("0", "#ffdeec"), (".48", "#ff9ecb"), ("1", "#8c4ee8")])
    rows = [
        "................",
        "..RRRR....RRRR..",
        ".RRRRRR..RRRRRR.",
        "RRRPPRRRRRRRRRRR",
        "RRPPRRRRRRRRRRRR",
        "RRRRRRRRRRRRRRRR",
        "RRRRRRRRRRRRRRRR",
        ".RRRRRRRRRRRRRR.",
        "..RRRRRRRRRRRR..",
        "...RRRRRRRRRR...",
        "....RRRRRRRR....",
        ".....RRRRRR.....",
        "......RRRR......",
        ".......RR.......",
        "................",
        "................",
    ]
    colors = {"R": "#ff3f84", "P": "#ffd5e5"}
    pixels = ""
    for ri, row in enumerate(rows):
        for ci, cell in enumerate(row):
            if cell in colors:
                shadow = colors["R"] if cell == "R" else colors["P"]
                pixels += f'<rect x="{80+ci*22}" y="{77+ri*22}" width="22" height="22" fill="{shadow}"/>'
    body = f"""
    <rect width="512" height="512" fill="url(#bg)"/>
    <rect width="512" height="512" fill="url(#grid)" opacity=".65"/>
    <circle cx="256" cy="255" r="185" fill="#ff3f84" opacity=".23" filter="url(#soft)"/>
    <g filter="url(#shadow)" transform="translate(0 5)">{pixels}</g>
    {star(94, 103, 19, "#ffe971")}{star(422, 96, 16, "#fff")}{star(421, 401, 19, "#ffe971")}{star(90, 402, 14, "#fff")}
    <g fill="#fff" opacity=".72">
      <rect x="336" y="145" width="12" height="12" rx="2" transform="rotate(22 342 151)"/>
      <rect x="143" y="341" width="10" height="10" rx="2" transform="rotate(-18 148 346)"/>
    </g>
    """
    return frame(body, defs)


AVATARS = [
    ("golden-goal", "Golden Goal", "golden_goal"),
    ("arcade-bot", "Arcade Bot", "arcade_bot"),
    ("cosmic-cat", "Cosmic Cat", "cosmic_cat"),
    ("pixel-dragon", "Pixel Dragon", "pixel_dragon"),
    ("retro-controller", "Retro Controller", "retro_controller"),
    ("rocket-kid", "Rocket Kid", "rocket_kid"),
    ("neon-ninja", "Neon Ninja", "neon_ninja"),
    ("champion-crown", "Champion Crown", "champion_crown"),
    ("turbo-racer", "Turbo Racer", "turbo_racer"),
    ("pizza-pal", "Pizza Pal", "pizza_pal"),
    ("shark-squad", "Shark Squad", "shark_squad"),
    ("pixel-heart", "Pixel Heart", "pixel_heart"),
]


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    TMP.mkdir(parents=True, exist_ok=True)
    gallery = []
    for slug, label, func in AVATARS:
        svg = globals()[func]()
        svg_path = TMP / f"{slug}.svg"
        html_path = TMP / f"{slug}.html"
        svg_path.write_text(svg, encoding="utf-8")
        html_path.write_text(
            "<!doctype html><meta charset='utf-8'><style>"
            "html,body{margin:0;width:512px;height:512px;overflow:hidden;background:transparent}"
            "svg{display:block}</style>" + svg,
            encoding="utf-8",
        )
        gallery.append((slug, label, svg))

    cards = "".join(
        f'<figure><div class="circle">{svg}</div><figcaption>{escape(label)}</figcaption></figure>'
        for slug, label, svg in gallery
    )
    (TMP / "gallery.html").write_text(
        """<!doctype html><meta charset="utf-8">
        <style>
        *{box-sizing:border-box}body{margin:0;padding:44px;background:#042c33;color:#eafffb;font:800 20px Inter,Arial,sans-serif}
        main{display:grid;grid-template-columns:repeat(4,1fr);gap:30px;max-width:1180px;margin:auto}
        figure{margin:0;text-align:center}.circle{width:256px;height:256px;border-radius:50%;overflow:hidden;margin:auto;
        box-shadow:0 18px 42px #00171fa8,0 0 0 3px #72f3cb42}.circle svg{width:100%;height:100%;display:block}
        figcaption{margin-top:14px}</style><main>""" + cards + "</main>",
        encoding="utf-8",
    )
    print(f"Generated {len(AVATARS)} avatar drawing sources in {TMP}")
    print(f"Rasterize each {TMP}/<slug>.html to {OUT}/<slug>.png at 512x512")


if __name__ == "__main__":
    main()

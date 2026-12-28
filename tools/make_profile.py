"""Draws the SVG artwork used by the profile README. Run: MONO_TTF=<JetBrainsMono.ttf> python3 tools/make_profile.py

Letters are drawn as shapes and pictures are embedded, so the page looks the same on every device.
README.md loads the files through cdn.jsdelivr.net, pinned to a commit, because Safari stalls on
raw.githubusercontent.com. After changing the artwork: commit and push it, then run
python3 tools/make_readme.py <new commit id>, commit and push again.
"""
import base64
import glob
import os
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTCollection, TTFont
from fontTools.varLib.instancer import instantiateVariableFont

AVENIR = "/System/Library/Fonts/Avenir Next.ttc"
MONO_TTF = os.environ.get("MONO_TTF", "JetBrainsMono.ttf")
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "assets")
SANS, MONO = "sans", "mono"
INK, GREY, CHERRY = "#140F1F", "#565264", "#C81F33"
# name: (base, light reflection, deep edge), one colour family each
HUES = {
    "cherry": ("#C81F33", "#EE6072", "#7E0E1D"), "leather": ("#8A4B24", "#C98A5C", "#4C2510"), "green": ("#1F7A3D", "#55B877", "#0F4A22"),
    "sky": ("#0B6AA8", "#4DA9E0", "#063F68"), "graphite": ("#343A46", "#717A8B", "#171B23"), "brick": ("#B93C10", "#EC7E55", "#742206"),
    "teal": ("#0B766C", "#3BB3A6", "#064A44"), "amber": ("#A85400", "#E59A45", "#6B3500"), "cobalt": ("#1D4ED8", "#5B86F5", "#12338F"),
    "orange": ("#BF4A06", "#F28B45", "#7A2C00"),
}
CALM = "@media (prefers-reduced-motion:reduce){*{animation:none!important}}"


class Face:
    def __init__(self, font):
        self.f, self.gs, self.cmap = font, font.getGlyphSet(), font.getBestCmap()
        self.upm = font["head"].unitsPerEm
        self.kern = font["kern"].kernTables[0].kernTable if "kern" in font and hasattr(font["kern"].kernTables[0], "kernTable") else {}

    def run(self, s):
        x, prev, out = 0, None, []
        for ch in s:
            g = self.cmap[ord(ch)]
            x += self.kern.get((prev, g), 0)
            out.append((g, x))
            x += self.gs[g].width
            prev = g
        return out, x


_faces = {}


def face(font, weight):
    if font == MONO:
        key = (MONO, 500 if weight < 600 else 700)
        if key not in _faces:
            _faces[key] = Face(instantiateVariableFont(TTFont(MONO_TTF), {"wght": key[1]}))
    else:
        name = {400: "Regular", 500: "Medium", 600: "Demi Bold", 700: "Bold", 800: "Heavy"}[weight]
        key = (SANS, name)
        if key not in _faces:
            _faces[key] = Face(next(f for f in TTCollection(AVENIR).fonts if f["name"].getDebugName(4) == "Avenir Next " + name))
    return _faces[key]


def width(s, size, weight=400, font=SANS):
    f = face(font, weight)
    return f.run(s)[1]*size/f.upm


def t(x, y, s, size, weight=400, fill="#fff", font=SANS, anchor="start", extra="", room=None):
    """Draw text. With room set, the size shrinks until the text fits that width."""
    if room:
        size = min(size, size*room/width(s, size, weight, font))
    f = face(font, weight)
    k = size/f.upm
    x -= {"start": 0, "middle": .5, "end": 1}[anchor]*width(s, size, weight, font)
    pen = SVGPathPen(f.gs, ntos=lambda v: f"{v:.1f}".rstrip("0").rstrip("."))
    for g, gx in f.run(s)[0]:
        f.gs[g].draw(TransformPen(pen, (k, 0, 0, -k, x+gx*k, y)))
    return f'<path d="{pen.getCommands()}" fill="{fill}" {extra}/>'


def svg(w, h, body, label, css=""):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" '
            f'aria-label="{label}"><title>{label}</title><style>{css}{CALM}</style>{body}</svg>\n')


def shadow(x, y, w, h, r, color, spread, strength):
    """Soft shadow from stacked plain shapes. Blur filters make Safari repaint slowly and leave broken edges."""
    n = 8
    return "".join(f'<rect x="{x-g:.1f}" y="{y-g:.1f}" width="{w+2*g:.1f}" height="{h+2*g:.1f}" rx="{r+g:.1f}" fill="{color}" opacity="{strength/n:.3f}"/>'
                   for g in (spread*(1-i/n) for i in range(n)))


def candy(i, x, y, w, h, r, hue):
    """Glossy single-hue surface: reflection top left, depth bottom right, bright edge, tinted shadow."""
    base, light, deep = HUES[hue]
    return f'''<defs>
<radialGradient id="hl{i}" gradientUnits="userSpaceOnUse" cx="{x+w*.12}" cy="{y}" r="{max(w*.55,h)}"><stop offset="0" stop-color="{light}" stop-opacity=".75"/><stop offset="1" stop-color="{light}" stop-opacity="0"/></radialGradient>
<radialGradient id="dp{i}" gradientUnits="userSpaceOnUse" cx="{x+w}" cy="{y+h}" r="{max(w*.7,h)}"><stop offset="0" stop-color="{deep}" stop-opacity=".85"/><stop offset="1" stop-color="{deep}" stop-opacity="0"/></radialGradient>
<linearGradient id="ed{i}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fff" stop-opacity=".7"/><stop offset=".35" stop-color="#fff" stop-opacity=".14"/><stop offset="1" stop-color="#fff" stop-opacity=".1"/></linearGradient>
<clipPath id="cp{i}"><rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}"/></clipPath></defs>
{shadow(x+16, y+18, w-32, h-8, r-4, deep, 14, .5)}
<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{base}"/>
<g clip-path="url(#cp{i})"><rect x="{x}" y="{y}" width="{w}" height="{h}" fill="url(#hl{i})"/><rect x="{x}" y="{y}" width="{w}" height="{h}" fill="url(#dp{i})"/></g>
<rect x="{x+1.5}" y="{y+1.5}" width="{w-3}" height="{h-3}" rx="{r-1.5}" fill="none" stroke="url(#ed{i})" stroke-width="3"/>'''


def pic(name):
    p = glob.glob(os.path.join(HERE, "source", name + ".*"))[0]
    kind = "png" if p.endswith("png") else "jpeg"
    return f"data:image/{kind};base64," + base64.b64encode(open(p, "rb").read()).decode()


def icon(i, name, x, y, s, cls=""):
    """App icon with rounded corners, a soft shadow and a thin edge."""
    r = s*.225
    return (f'<defs><clipPath id="ic{i}"><rect x="{x}" y="{y}" width="{s}" height="{s}" rx="{r:.1f}"/></clipPath></defs>' + shadow(x+s*.07, y+s*.1, s*.86, s*.92, r, "#0B0710", s*.09, .34)
            + f'<g {cls}><image href="{pic("icon-"+name)}" x="{x}" y="{y}" width="{s}" height="{s}" preserveAspectRatio="xMidYMid slice" clip-path="url(#ic{i})"/>'
            f'<rect x="{x+1}" y="{y+1}" width="{s-2}" height="{s-2}" rx="{r-1:.1f}" fill="none" stroke="#000" stroke-opacity=".16" stroke-width="2"/></g>')


def screen(i, shots, x, y, w, h, r, delay=0):
    """One or two real screenshots that take turns."""
    b = f'<defs><clipPath id="sc{i}"><rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}"/></clipPath></defs><g clip-path="url(#sc{i})">'
    for k, s in enumerate(shots):
        b += f'<image {"class=%csw%s%c" % (34, i, 34) if k else ""} href="{pic(s)}" x="{x}" y="{y}" width="{w}" height="{h}" preserveAspectRatio="xMidYMin slice"/>'
    css = (f"@keyframes sw{{0%,44%{{opacity:0}}50%,94%{{opacity:1}}100%{{opacity:0}}}}.sw{i}{{animation:sw 10s infinite steps(5);animation-delay:{delay}s}}" if len(shots) > 1 else "")
    return b + "</g>", css


def phone(i, shots, x, y, w, delay=0):
    h, r = w*2.166, w*.165
    s, css = screen(i, shots, x+w*.035, y+w*.035, w*.93, h-w*.07, r-w*.03, delay)
    return (shadow(x+6, y+12, w-12, h, r, "#000", 20, .42) + f'<rect x="{x}" y="{y}" width="{w}" height="{h:.1f}" rx="{r:.1f}" fill="#0A0A0C"/>'
            f'<rect x="{x+1}" y="{y+1}" width="{w-2}" height="{h-2:.1f}" rx="{r-1:.1f}" fill="none" stroke="#fff" stroke-opacity=".42" stroke-width="2"/>' + s), css


def mac(i, shots, x, y, w, ratio, delay=0):
    h = w*ratio
    s, css = screen(i, shots, x+7, y+7, w-14, h-14, 13, delay)
    return (shadow(x+6, y+12, w-12, h, 18, "#000", 20, .42) + f'<rect x="{x}" y="{y}" width="{w}" height="{h:.1f}" rx="19" fill="#0A0A0C"/>'
            f'<rect x="{x+1}" y="{y+1}" width="{w-2}" height="{h-2:.1f}" rx="18" fill="none" stroke="#fff" stroke-opacity=".38" stroke-width="2"/>' + s), css


def chips(x, y, tags, size=25):
    b = ""
    for s in tags:
        w = width(s, size, 600) + size*1.7
        b += f'<rect x="{x}" y="{y}" width="{w:.1f}" height="{size*1.85:.1f}" rx="{size*.925:.1f}" fill="#000" opacity=".26"/>' + t(x+w/2, y+size*1.28, s, size, 600, anchor="middle")
        x += w + size*.5
    return b


IPHONE, MAC = "iPhone and iPad", "Mac"
APPS = [  # file, name, hue, two lines, platform, id, picture height ratio
    ("notesx", "Notes X", "cherry", ("Handwritten notes, 3D", "sketches and flashcards."), IPHONE, 6837386472, 0),
    ("diary", "Daily Diary Notes", "leather", ("A private diary that", "behaves like a real book."), IPHONE, 6795324786, 0),
    ("codequest", "Code Quest Pro", "green", ("Learn C, C++ and Python", "and run code offline."), IPHONE, 6816425215, 0),
    ("capture", "3D Capture Pro", "sky", ("Turns photos of real", "objects into 3D models."), IPHONE, 6823909099, 0),
    ("control", "Control Pro", "graphite", ("A trackpad, keyboard and", "live screen for your Mac."), IPHONE, 6792541452, 0),
    ("birthdays", "Birthdays Reminder Pro", "brick", ("Countdowns and reminders", "for every birthday."), IPHONE, 6754542389, 0),
    ("prompt", "Prompt Notes Pro", "teal", ("Keeps your AI prompts", "and code snippets ready."), MAC, 6761737451, .62),
    ("fur", "Fur Explorer", "amber", ("Browse files on a shelf,", "not in a folder tree."), MAC, 6829046329, .61),
    ("studio", "3D Capture Pro Studio", "cobalt", ("Builds the 3D models", "right on your Mac."), MAC, 6823922269, .6),
]


def frame(w, h, hue):
    """Card with everything inside clipped to its shape, so devices can rise from the bottom edge."""
    return candy("a", 12, 8, w-24, h-42, 44, hue), f'<defs><clipPath id="card"><rect x="14" y="10" width="{w-28}" height="{h-46}" rx="42"/></clipPath></defs><g clip-path="url(#card)">'


def app_card(k):
    f, name, hue, desc, plat, _, ratio = APPS[k]
    w, h = 800, 400
    top, clip = frame(w, h, hue)
    d = -(k*1.3) % 10 - 10
    if ratio:
        dev, css = mac("d", [f"shot-{f}-0", f"shot-{f}-1"], 452, 96, 420, ratio, d)
        room = 380
    else:
        dev, css = phone("d", [f"shot-{f}-0", f"shot-{f}-1"], 536, 48, 200, d)
        room = 456
    b = top + clip + dev + "</g>" + icon("m", f, 48, 46, 112) + chips(182, 79, [plat])
    b += t(48, 226, name, 50, 800, room=room) + t(48, 280, desc[0], 32, 500, room=room) + t(48, 322, desc[1], 32, 500, room=room)
    return svg(w, h, b, f"{name} for {plat}. {desc[0]} {desc[1]}", css)


def notes_wide():
    w, h = 1624, 500
    top, clip = frame(w, h, "cherry")
    b, css = top + clip, ""
    for i, (x, y, s) in enumerate(((1310, 118, "shot-notesx-2"), (858, 118, "shot-notesx-1"), (1070, 46, "shot-notesx-0"))):
        p, _ = phone(f"n{i}", [s], x, y, 206 if i < 2 else 232)
        b += p
    b += "</g>" + icon("m", "notesx", 62, 56, 138) + chips(224, 98, [IPHONE, "Apple Pencil"], 28)
    b += t(62, 292, "Notes X", 88, 800) + t(64, 352, "Handwritten notes, 3D sketches, flashcards", 36, 500, room=740) + t(64, 400, "and grid paper, all in one playful notebook.", 36, 500, room=740)
    return svg(w, h, b, "Notes X for iPhone and iPad. Handwritten notes, 3D sketches, flashcards and grid paper.", css)


def orange(mobile=False):
    label = "Orange OS. An operating system written from scratch, with its own kernel, filesystem and desktop."
    shots = ["shot-orange-0", "shot-orange-1"]
    if mobile:
        w, h = 800, 720
        top, clip = frame(w, h, "orange")
        dev, css = mac("o", shots, 48, 318, 704, .625)
        b = top + clip + dev + "</g>" + t(48, 116, "Orange OS", 70, 800) + t(48, 172, "An operating system written from scratch,", 34, 500, room=700) + t(48, 216, "with its own kernel, files and desktop.", 34, 500, room=700) + chips(48, 244, ["Zig", "x86_64", "Open source"], 25)
    else:
        w, h = 1624, 540
        top, clip = frame(w, h, "orange")
        dev, css = mac("o", shots, 800, 60, 760, .625)
        b = top + clip + dev + "</g>" + t(62, 178, "Orange OS", 92, 800) + t(64, 246, "An operating system written from scratch.", 36, 500, room=690) + t(64, 294, "Its own kernel, filesystem, display", 36, 500, room=690)
        b += t(64, 342, "server and desktop. Not based on Linux.", 36, 500, room=690) + chips(64, 382, ["Zig", "x86_64", "Open source"], 28)
    return svg(w, h, b, label, css)


# ---- drawings for the open source cards, in a 250 x 250 panel ----
def bar(x, y, w, h=12, o=.55, extra=""):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{h/2}" fill="#fff" opacity="{o}" {extra}/>'


def art_visa():
    return ('<rect x="52" y="22" width="146" height="206" rx="18" fill="#fff" opacity=".95"/><g fill="none" stroke="#063F68" stroke-width="7"><circle cx="125" cy="98" r="40"/><ellipse cx="125" cy="98" rx="17" ry="40"/><path d="M85 98h80"/></g>'
            '<rect x="82" y="162" width="86" height="12" rx="6" fill="#063F68"/><rect x="96" y="186" width="58" height="10" rx="5" fill="#063F68" opacity=".5"/>'
            '<g class="ck"><rect x="158" y="164" width="68" height="68" rx="20" fill="#1F9D4D" stroke="#fff" stroke-width="6"/><path d="M175 198l13 13 22-25" fill="none" stroke="#fff" stroke-width="11" stroke-linecap="round" stroke-linejoin="round"/></g>',
            "@keyframes ck{0%,30%{opacity:0}36%,92%{opacity:1}100%{opacity:0}}.ck{animation:ck 6s infinite steps(4)}")


def art_vote():
    b = "".join(f'<g><circle cx="{x}" cy="{y}" r="22" fill="#fff"/><path d="M{x-38} {y+66}a38 36 0 0 1 76 0z" fill="#fff"/></g>' for x, y in ((62, 58), (188, 58), (125, 40)))
    b += "".join(f'<rect x="28" y="{146+i*30}" width="194" height="18" rx="9" fill="#fff" opacity=".25"/><rect class="v{i}" x="28" y="{146+i*30}" width="{w}" height="18" rx="9" fill="#fff"/>' for i, w in enumerate((150, 92, 48)))
    return b, "@keyframes vt{0%{opacity:.35}30%,100%{opacity:1}}.v0,.v1,.v2{animation:vt 4s infinite steps(4)}.v1{animation-delay:.5s}.v2{animation-delay:1s}"


def art_offline():
    return ('<rect x="38" y="44" width="174" height="122" rx="14" fill="#fff" opacity=".95"/><path d="M16 176h218l-14 24a10 10 0 0 1-9 5H39a10 10 0 0 1-9-5z" fill="#fff"/>'
            '<rect x="91" y="71" width="68" height="68" rx="13" fill="#343A46"/><rect x="109" y="89" width="32" height="32" rx="7" fill="#fff" class="cp"/>'
            '<path d="M105 60v11M125 60v11M145 60v11M105 139v11M125 139v11M145 139v11M80 85h11M80 105h11M80 125h11M159 85h11M159 105h11M159 125h11" stroke="#343A46" stroke-width="7" stroke-linecap="round"/>',
            "@keyframes cp{0%,60%,100%{opacity:1}80%{opacity:.35}}.cp{animation:cp 3s infinite steps(4)}")


def art_chart():
    return ('<g fill="none" stroke="#fff" stroke-width="8" stroke-linejoin="round"><rect x="28" y="28" width="194" height="194" rx="4"/><path d="M28 28L222 222M222 28L28 222M125 28L222 125 125 222 28 125z"/></g>'
            + "".join(f'<circle class="h{i%3}" cx="{x}" cy="{y}" r="9" fill="#FFE1A6"/>' for i, (x, y) in enumerate(((125, 78), (76, 50), (50, 172), (125, 172), (200, 76), (172, 125)))),
            "@keyframes gl{0%,60%,100%{opacity:1}80%{opacity:.3}}.h0,.h1,.h2{animation:gl 4s infinite steps(4)}.h1{animation-delay:1.3s}.h2{animation-delay:2.6s}")


CODE = [
    ("immigration", "ImmigrationOS", "sky", ("Checks visa eligibility in", "a chat, with a local AI."), ("React", "FastAPI"), art_visa),
    ("consensus", "Consensus", "teal", ("Humans and AI discuss,", "then vote as a group."), ("Python", "Docker"), art_vote),
    ("offline", "Offline AI for macOS", "graphite", ("Runs AI models on your", "Mac, without the cloud."), ("Ollama", "Open WebUI"), art_offline),
    ("jyotish", "Jyotish Vedic", "amber", ("Kundli, Dasha and Panchang", "worked out in the browser."), ("JavaScript",), art_chart),
]


def code_card(c):
    _, title, hue, desc, tags, art = c
    w, h, ax = 800, 390, 502
    body, css = art()
    b = candy("a", 12, 8, w-24, h-42, 44, hue)
    b += f'<rect x="{ax}" y="57" width="250" height="250" rx="30" fill="#000" opacity=".24"/><rect x="{ax+1}" y="58" width="248" height="248" rx="29" fill="none" stroke="#fff" stroke-opacity=".18" stroke-width="2"/><g transform="translate({ax} 57)">{body}</g>'
    b += t(48, 114, title, 50, 800, room=424) + t(48, 172, desc[0], 31, 500, room=424) + t(48, 212, desc[1], 31, 500, room=424) + chips(48, 262, tags, 24)
    return svg(w, h, b, f"{title}. {desc[0]} {desc[1]}", css)


def paper(w, h):
    """Plain white card with a thin edge and a soft shadow."""
    return shadow(32, 30, w-64, h-62, 46, INK, 16, .2) + f'<rect x="13" y="9" width="{w-26}" height="{h-44}" rx="51" fill="#fff" stroke="#DDD9E2" stroke-width="2"/>'


def shelf(x, y, s, gap):
    b, css = "", "@keyframes pr{0%,86%,100%{transform:translateY(0)}92%{transform:translateY(9px)}}"
    for k, a in enumerate(APPS):
        b += icon(f"h{k}", a[0], x+(k % 3)*(s+gap), y+(k//3)*(s+gap), s, f'class="p{k}"')
        css += f".p{k}{{animation:pr 9s infinite steps(3);animation-delay:{k*.9:.1f}s}}"
    return b, css


def hero(mobile=False):
    label = "Vishwateja S B. Software Developer and AI Data Analyst. 9 apps on the App Store and one operating system from scratch."
    if mobile:
        w, h = 800, 1150
        ic, css = shelf(82, 400, 192, 30)
        b = paper(w, h) + t(56, 158, "Vishwateja S B", 104, 700, INK, room=688) + t(58, 222, "Software Developer and AI Data Analyst", 38, 500, GREY, room=684)
        b += t(58, 296, "9 apps on the App Store.", 44, 700, INK, room=684) + t(58, 350, "One operating system from scratch.", 44, 700, CHERRY, room=684) + ic
    else:
        w, h = 1624, 640
        ic, css = shelf(1040, 52, 154, 28)
        b = paper(w, h) + t(76, 236, "Vishwateja S B", 132, 700, INK, room=880) + t(82, 306, "Software Developer and AI Data Analyst", 42, 500, GREY, room=880)
        b += t(82, 412, "9 apps on the App Store.", 50, 700, INK, room=880) + t(82, 476, "One operating system from scratch.", 50, 700, CHERRY, room=880) + ic
    return svg(w, h, b, label, css)


STATS = [("9", "App Store apps", "cherry"), ("3", "of them for Mac", "cobalt"), ("1", "OS from scratch", "orange"), ("12+", "public repos", "teal")]


def stats(mobile=False):
    w, h = (800, 590) if mobile else (1624, 300)
    b = ""
    for i, (n, l, hue) in enumerate(STATS):
        x, y = (12+(i % 2)*394, 8+(i//2)*290) if mobile else (12+i*403, 8)
        cw = 382 if mobile else 391
        b += candy(f"s{i}", x, y, cw, 250, 40, hue) + t(x+cw/2, y+134, n, 96, 800, anchor="middle", room=cw-84) + t(x+cw/2, y+196, l, 34, 600, anchor="middle", room=cw-56)
    return svg(w, h, b, "9 App Store apps, 3 of them for Mac, 1 operating system from scratch, 12+ public repos")


KEYS = ["Swift", "SwiftUI", "Metal", "Zig", "C", "Python", "TypeScript", "React", "FastAPI", "PostgreSQL", "MySQL", "Docker", "Firebase", "Git"]
LINKS = [("website", "Website", "cherry", '<circle cx="0" cy="0" r="21"/><ellipse cx="0" cy="0" rx="9" ry="21"/><path d="M-21 0h42"/>', 1),
         ("store", "App Store", "cobalt", '<rect x="-21" y="-21" width="18" height="18" rx="5"/><rect x="3" y="-21" width="18" height="18" rx="5"/><rect x="-21" y="3" width="18" height="18" rx="5"/><rect x="3" y="3" width="18" height="18" rx="5"/>', 0),
         ("email", "Email", "teal", '<path d="M-24 -13a5 5 0 0 1 5-5h38a5 5 0 0 1 5 5L0 3zM-24 -6L0 10 24-6V13a5 5 0 0 1-5 5h-38a5 5 0 0 1-5-5z"/>', 0)]


def link(name, hue, glyph, line):
    w, h = 520, 170
    tw = width(name, 40, 700)
    x = (w-tw-62)/2
    style = 'fill="none" stroke="#fff" stroke-width="5"' if line else 'fill="#fff"'
    return svg(w, h, candy("l", 12, 8, w-24, h-46, 62, hue) + f'<g transform="translate({x+22:.1f} 70)" {style}>{glyph}</g>' + t(x+62, 84, name, 40, 700), name)


def keys(mobile=False):
    w = 800 if mobile else 1624
    fs, kh, gap = 36, 96, 18
    rows, row, cur = [], [], 0
    for k in KEYS:
        kw = max(110, width(k, fs, 700) + 66)
        if cur + kw > w - 40:
            rows.append((row, cur-gap)); row, cur = [], 0
        row.append((k, kw)); cur += kw + gap
    rows.append((row, cur-gap))
    b, css, n = "", "@keyframes kp{0%,88%,100%{transform:translateY(0)}93%{transform:translateY(8px)}}", 0
    for r, (row, rw) in enumerate(rows):
        x, y = (w-rw)/2, 10 + r*(kh+32)
        for k, kw in row:
            b += (f'<rect x="{x}" y="{y+12}" width="{kw}" height="{kh}" rx="22" fill="#8C97A8"/><g class="k{n}"><rect x="{x}" y="{y}" width="{kw}" height="{kh}" rx="22" fill="#F3F5F8"/>'
                  f'<rect x="{x+1.5}" y="{y+1.5}" width="{kw-3}" height="{kh-3}" rx="20.5" fill="none" stroke="#C3CBD7" stroke-width="3"/><rect x="{x+16}" y="{y+8}" width="{kw-32}" height="7" rx="3.5" fill="#fff"/>'
                  + t(x+kw/2, y+61, k, fs, 700, "#142850", anchor="middle") + "</g>")
            css += f".k{n}{{animation:kp 7s infinite steps(3);animation-delay:{n*.5}s}}"
            x += kw + gap; n += 1
    return svg(w, 10 + len(rows)*(kh+32), b, "Toolbox: " + ", ".join(KEYS), css)


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    files = {"hero": hero(), "hero-mobile": hero(True), "stats": stats(), "stats-mobile": stats(True), "app-notesx-wide": notes_wide(),
             "orangeos": orange(), "orangeos-mobile": orange(True), "toolbox": keys(), "toolbox-mobile": keys(True)}
    files.update({"app-" + a[0]: app_card(k) for k, a in enumerate(APPS)})
    files.update({"code-" + c[0]: code_card(c) for c in CODE})
    files.update({"link-" + a: link(*r) for a, *r in LINKS})
    for n, s in files.items():
        open(os.path.join(OUT, n + ".svg"), "w", encoding="utf-8").write(s)
    print(len(files), "files,", sum(map(len, files.values()))//1024, "KB, largest", max((len(s)//1024, n) for n, s in files.items()))

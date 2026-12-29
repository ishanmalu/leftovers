"""Draws the README images in the style of ishanmalu.dev.

    pip install fonttools
    python3 docs/images.py <folder with the two fonts>

The fonts are Bricolage Grotesque and Geist Mono, from github.com/google/fonts.
GitHub does not load web fonts inside an image, so all text becomes outlines.
"""
import subprocess
import sys
from pathlib import Path

from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont

ROOT = Path(__file__).resolve().parent.parent
FONTS = Path(sys.argv[1])
BG, FG, MUT, ACC = "#09090a", "#f3f1ec", "#a3a19a", "#ff8fb1"
EASE = "cubic-bezier(.16,1,.3,1)"


class Face:
    def __init__(self, file, **axes):
        self.font = instantiateVariableFont(TTFont(FONTS / file), axes)
        self.glyphs, self.cmap = self.font.getGlyphSet(), self.font.getBestCmap()
        self.upm = self.font["head"].unitsPerEm

    def width(self, text, size, track=0):
        return sum(self.glyphs[self.cmap[ord(c)]].width * size / self.upm + track * size for c in text) - track * size

    def letters(self, text, x, y, size, track=0):
        """One path for each letter."""
        k, out = size / self.upm, []
        for c in text:
            glyph = self.glyphs[self.cmap[ord(c)]]
            pen = SVGPathPen(self.glyphs, ntos=lambda n: f"{n:.1f}".rstrip("0").rstrip("."))
            glyph.draw(TransformPen(pen, (k, 0, 0, -k, x, y)))
            if pen.getCommands():
                out.append(pen.getCommands())
            x += glyph.width * k + track * size
        return out

    def text(self, text, x, y, size, fill, track=0, anchor="start"):
        x -= {"start": 0, "middle": 0.5, "end": 1}[anchor] * self.width(text, size, track)
        return f'<path fill="{fill}" d="{"".join(self.letters(text, x, y, size, track))}"/>'


BRICOLAGE = "BricolageGrotesque[opsz,wdth,wght].ttf"
big = Face(BRICOLAGE, opsz=96, wdth=100, wght=500)
row = Face(BRICOLAGE, opsz=48, wdth=100, wght=600)
mono = Face("GeistMono[wght].ttf", wght=400)


def page(w, h, title, style, body, light):
    """The site's background: black, a dot grid, and a spotlight that brings the dots up."""
    x, y, r = light
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" role="img" aria-labelledby="t"><title id="t">{title}</title>
<defs>
<pattern id="d" width="34" height="34" patternUnits="userSpaceOnUse"><circle cx="17" cy="17" r="1.3" fill="#fff"/></pattern>
<radialGradient id="g"><stop offset="0" stop-color="#fff"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></radialGradient>
<mask id="m"><circle class="spot" cx="{x}" cy="{y}" r="{r * 0.72:.0f}" fill="url(#g)"/></mask>
<clipPath id="c"><rect width="{w}" height="{h}" rx="24"/></clipPath>
</defs>
<style>{style}
@media (prefers-reduced-motion:reduce){{*{{animation:none!important}}}}</style>
<g clip-path="url(#c)"><rect width="{w}" height="{h}" fill="{BG}"/>
<circle class="spot" cx="{x}" cy="{y}" r="{r}" fill="url(#g)" opacity=".12"/>
<rect width="{w}" height="{h}" fill="url(#d)" opacity=".07"/><rect width="{w}" height="{h}" fill="url(#d)" opacity=".6" mask="url(#m)"/>
{body}</g></svg>
"""


def hero():
    w, h, size = 1280, 600, 236
    x = (w - big.width("Leftovers.", size, 0.005)) / 2
    letters = big.letters("Leftovers.", x, 300, size, 0.005)
    title = "".join(
        f'<path class="l" style="animation-delay:{120 + i * 60}ms" fill="{ACC if i == len(letters) - 1 else FG}" d="{d}"/>' for i, d in enumerate(letters)
    )
    body = (
        title
        + f'<g class="l" style="animation-delay:.9s">{big.text("What Claude didn’t finish, waiting when you come back.", w / 2, 402, 43, MUT, -0.01, "middle")}</g>'
        + f'<g class="l" style="animation-delay:1.2s">{mono.text("A PLUGIN FOR CLAUDE CODE", w / 2, 522, 23, MUT, 0.2, "middle")}</g>'
    )
    style = f"""
.l{{animation:in 1.6s {EASE} both}}
@keyframes in{{from{{opacity:0;filter:blur(16px);transform:translateY(40px)}}60%{{filter:blur(0)}}}}
.spot{{animation:drift 14s ease-in-out infinite alternate}}
@keyframes drift{{to{{transform:translate(-560px,-60px)}}}}"""
    return page(w, h, "Leftovers. What Claude didn’t finish, waiting when you come back. A plugin for Claude Code.", style, body, (930, 330, 560))


def quests():
    """The site's quest line: it draws down the left and lights each item as it passes."""
    w, left, right, top, step = 1280, 132, 1216, 128, 108
    items = [("Add tests for the login form", "for Claude"), ("Fix the layout on small screens", "for Claude"), ("Choose the button colour", "for you")]
    end = top + step * len(items) + 58
    h, rail, seconds = end + 62, 76, 12
    body = [
        mono.text("3 THINGS LEFT FROM EARLIER", left, 78, 23, MUT, 0.16),
        f'<path d="M{rail} 0V{end}" stroke="#fff" stroke-opacity=".12" stroke-width="2"/>',
        f'<path class="trail" d="M{rail} 0V{end}" stroke="{FG}" stroke-opacity=".75" stroke-width="2" pathLength="1" stroke-dasharray="1"/>',
        f'<path d="M{left} {top}H{right}" stroke="#fff" stroke-opacity=".1"/>',
    ]
    style = [f".trail{{animation:draw {seconds}s linear infinite}}@keyframes draw{{0%{{stroke-dashoffset:1}}30%,100%{{stroke-dashoffset:0}}}}"]
    for i, (text, who) in enumerate(items):
        mid = top + step * i + step / 2
        at = 30 * mid / end  # percent of the loop when the line gets here
        body += [
            f'<circle cx="{rail}" cy="{mid}" r="8" fill="{BG}" stroke="#fff" stroke-opacity=".3" stroke-width="2"/>',
            f'<g class="q{i}"><circle cx="{rail}" cy="{mid}" r="22" fill="{ACC}" opacity=".16"/><circle cx="{rail}" cy="{mid}" r="10" fill="{ACC}"/></g>',
            f'<g opacity=".4">{row.text(text, left, mid + 17, 50, FG, -0.03)}</g>',
            f'<g class="q{i}">{row.text(text, left, mid + 17, 50, ACC, -0.03)}</g>',
            mono.text(who, right, mid + 9, 25, MUT, 0, "end"),
            f'<path d="M{left} {top + step * (i + 1)}H{right}" stroke="#fff" stroke-opacity=".1"/>',
        ]
        style.append(f".q{i}{{animation:q{i} {seconds}s {EASE} infinite}}@keyframes q{i}{{0%,{at:.1f}%{{opacity:0}}{at + 5:.1f}%,97%{{opacity:1}}100%{{opacity:0}}}}")
    body += [
        f'<circle cx="{rail}" cy="{end}" r="8" fill="{BG}" stroke="{FG}" stroke-width="2" stroke-dasharray="4 3"/>',
        mono.text("/leftovers:show continue 1", left, end + 9, 27, FG),
    ]
    title = "3 things left from earlier. For Claude: add tests for the login form, fix the layout on small screens. For you: choose the button colour."
    return page(w, h, title, "\n".join(style), "\n".join(body), (1000, 120, 520))


def icon():
    """The site's favicon is one dot. Here the first stop is lit, and the next one is still open."""
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64"><rect width="64" height="64" fill="{BG}"/>
<path d="M32 0V22" stroke="{FG}" stroke-width="2.5"/><path d="M32 22V64" stroke="#3b3a37" stroke-width="2.5"/>
<circle cx="32" cy="22" r="13" fill="{ACC}" opacity=".18"/><circle cx="32" cy="22" r="8.5" fill="{ACC}"/>
<circle cx="32" cy="46" r="7" fill="{BG}" stroke="{FG}" stroke-width="2.5"/></svg>"""


(ROOT / "docs/hero.svg").write_text(hero())
(ROOT / "docs/quests.svg").write_text(quests())
subprocess.run(["rsvg-convert", "-w", "1024", "-o", ROOT / ".claude-plugin/icon.png"], input=icon().encode(), check=True)

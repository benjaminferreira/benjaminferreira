"""Builds the profile SVGs in assets/: the header and the project cards,
each in a light and a dark version.

Everything is drawn in the benjaminferreira.dev stationery style. Shippori
Antique B1 (SIL Open Font License) is subset to the glyphs used and embedded
as base64 woff2, since GitHub blocks external fonts in SVGs.

The sticky note on the header reads its text from currently.txt.

Usage:
    pip install fonttools brotli
    python scripts/build_svgs.py path/to/ShipporiAntiqueB1-Regular.ttf
"""

import base64
import io
import sys
from pathlib import Path

from fontTools import subset
from fontTools.ttLib import TTFont

ROOT = Path(__file__).resolve().parent.parent

NAME = "Benjamin Ferreira"
ROLE = "Senior front-end engineer"
TAGS = " · accessibility · design systems"
PLACE = "Overland Park, KS"
HIGHLIGHT = "front-end"
NOTE_LABEL = "currently"

NAME_SIZE = 56
ROLE_SIZE = 22
PLACE_SIZE = 15
NOTE_SIZE = 16

# Header layout, in viewBox units
VIEW_W, VIEW_H = 900, 364
CARD_X, CARD_Y, CARD_W, CARD_H = 40, 46, 800, 230
TEXT_X = 150
LINE_START = CARD_Y + 58  # first ruled line
LINE_GAP = 30

# Text sits just above a ruled line, like writing on notebook paper
NAME_Y = LINE_START + LINE_GAP - 2  # second line
ROLE_Y = LINE_START + LINE_GAP * 3 - 2  # fourth line
PLACE_Y = LINE_START + LINE_GAP * 5 - 3  # sixth line, near the bottom

# Tapes: (center x, center y, width, angle). Centered on the card edge
# so about half of each strip hangs off the paper.
TAPES = [
	(122, CARD_Y + 2, 132, -5),
	(CARD_X + CARD_W - 20, CARD_Y + 16, 112, 36),
]
TAPE_H = 34

# Sticky note, hanging off the bottom-right of the card
NOTE_X, NOTE_Y, NOTE_W, NOTE_H, NOTE_ANGLE = 690, 250, 168, 96, 3

CARDS = [
	{
		"slug": "vex",
		"title": "VEX Emcee",
		"lines": ["Phone-first companion app for", "VEX Robotics tournament emcees"],
		"tech": "Next.js · React · TypeScript",
		"chip": "live demo",
		"chip_color": "chip_live",
		"tape": "tape_matcha",
		"tape_angle": -1.5,
		"tilt": -0.8,
		"alt": "VEX Emcee: phone-first companion app for VEX Robotics tournament emcees. Next.js, React, TypeScript. Live demo.",
	},
	{
		"slug": "2ndhand",
		"title": "2ndhand",
		"lines": ["Notes on your favorite thrift", "stores, all in one place"],
		"tech": "Next.js · React · Tailwind",
		"chip": "in progress",
		"chip_color": "chip_wip",
		"tape": "tape_kitsune",
		"tape_angle": 1.5,
		"tilt": 0.8,
		"alt": "2ndhand: notes on your favorite thrift stores, all in one place. Next.js, React, Tailwind. In progress.",
	},
]

# Project card layout
C_VIEW_W, C_VIEW_H = 440, 244
C_X, C_Y, C_W, C_H = 16, 26, 408, 196
C_TEXT_X = 40
CHIP_SIZE = 16
CHIP_PAD = 8

THEMES = {
	"light": {
		"paper": "#fbf9f4",
		"lines": "#e8e5e0",
		"card_lines": "#c8d4dc",
		"margin": "#f0a59e",
		"ink": "#393637",
		"graphite": "#4a4a4a",
		"muted": "#767676",
		"shadow": "rgba(28, 28, 28, 0.18)",
		"tape_a": "#e8c4c4",
		"tape_b": "#b0c4c4",
		"tape_matcha": "#c4ccb0",
		"tape_kitsune": "#d4bc9c",
		"tape_opacity": 0.85,
		"highlight": "#f2ee8e",
		"chip_live": "#2b2829",
		"chip_wip": "#5f5c5d",
		"chip_text": "#fbf9f4",
		"pen": "#008080",
		"note": "#f2ee8e",
		"note_glue": "#e4df78",
	},
	"dark": {
		"paper": "#ece7dc",
		"lines": "#dcd6cb",
		"card_lines": "#b9c6cf",
		"margin": "#e0948d",
		"ink": "#2b2829",
		"graphite": "#3f3d3d",
		"muted": "#6b6869",
		"shadow": "rgba(0, 0, 0, 0.55)",
		"tape_a": "#d9adad",
		"tape_b": "#9fb6b6",
		"tape_matcha": "#b3bc9d",
		"tape_kitsune": "#c4aa88",
		"tape_opacity": 0.9,
		"highlight": "#e6e07a",
		"chip_live": "#1f1d1e",
		"chip_wip": "#555253",
		"chip_text": "#f6f2ea",
		"pen": "#007373",
		"note": "#e6e07a",
		"note_glue": "#d6d066",
	},
}


def subset_font(src: Path, text: str) -> tuple[str, TTFont]:
	"""Returns base64 woff2 of the glyphs in `text`, plus the full font for metrics."""
	options = subset.Options()
	options.flavor = "woff2"
	options.layout_features = ["kern", "liga"]
	options.name_IDs = ["*"]  # keeps the copyright and license strings
	font = TTFont(src)
	subsetter = subset.Subsetter(options)
	subsetter.populate(text=text)
	subsetter.subset(font)
	buffer = io.BytesIO()
	font.save(buffer)
	return base64.b64encode(buffer.getvalue()).decode("ascii"), TTFont(src)


def text_width(font: TTFont, text: str, size: float) -> float:
	"""Advance width of `text` at `size`, without kerning."""
	cmap = font.getBestCmap()
	hmtx = font["hmtx"]
	units = font["head"].unitsPerEm
	return sum(hmtx[cmap[ord(ch)]][0] for ch in text) * size / units


def wrap(font: TTFont, text: str, size: float, max_w: float) -> list[str]:
	"""Greedy word wrap using the font's own metrics."""
	lines, line = [], ""
	for word in text.split():
		trial = f"{line} {word}".strip()
		if line and text_width(font, trial, size) > max_w:
			lines.append(line)
			line = word
		else:
			line = trial
	return lines + [line] if line else lines


def squiggle(x0: float, x1: float, y: float, amp: float = 3.5, half: float = 16) -> str:
	"""A smooth wavy underline. The T command keeps each curve tangent to the last."""
	steps = max(2, round((x1 - x0) / half))
	half = (x1 - x0) / steps
	d = f"M{x0:.1f} {y:.1f} q{half / 2:.1f} {-amp:.1f} {half:.1f} 0"
	return d + f" t{half:.1f} 0" * (steps - 1)


def tape_path(w: float, h: float) -> str:
	"""Washi tape strip: straight top and bottom, torn zigzag ends, drawn around its center."""
	x0, y0 = -w / 2, -h / 2
	teeth = 4
	tooth = h / teeth
	right = " ".join(f"L{x0 + w - (3 if i % 2 else 0):.1f} {y0 + i * tooth:.1f}" for i in range(1, teeth + 1))
	left = " ".join(f"L{x0 + (3 if i % 2 else 0):.1f} {y0 + h - i * tooth:.1f}" for i in range(1, teeth + 1))
	return f"M{x0:.1f} {y0:.1f} L{x0 + w:.1f} {y0:.1f} {right} L{x0:.1f} {y0 + h:.1f} {left} Z"


def tape(x: float, y: float, w: float, angle: float, color: str, opacity: float, cls: str = "") -> str:
	return (
		f'<g transform="translate({x} {y}) rotate({angle})">'
		f'<path class="tape {cls}" d="{tape_path(w, TAPE_H if not cls.startswith("card") else 30)}" fill="{color}" opacity="{opacity}" />'
		f"</g>"
	)


def svg_open(w: int, h: int, title: str, font_b64: str, theme: dict, extra_css: str = "") -> str:
	return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-labelledby="title">
<title id="title">{title}</title>
<!-- Font: Shippori Antique B1, SIL Open Font License 1.1. Subset to the glyphs used here. -->
<style>
@font-face {{ font-family: "Shippori"; src: url(data:font/woff2;base64,{font_b64}) format("woff2"); }}
text {{ font-family: "Shippori", "Hiragino Sans", system-ui, sans-serif; }}
{extra_css}
</style>
<defs>
<filter id="shadow" x="-10%" y="-20%" width="120%" height="150%">
  <feDropShadow dx="0" dy="6" stdDeviation="8" flood-color="{theme["shadow"]}" />
</filter>
<filter id="note-shadow" x="-20%" y="-20%" width="140%" height="160%">
  <feDropShadow dx="1" dy="4" stdDeviation="4" flood-color="{theme["shadow"]}" />
</filter>
</defs>
"""


def sticky_note(theme: dict, font: TTFont, text: str) -> str:
	lines = wrap(font, text, NOTE_SIZE, NOTE_W - 32)[:3]
	cx, cy = NOTE_X + NOTE_W / 2, NOTE_Y + NOTE_H / 2
	body = "".join(
		f'<text x="{NOTE_X + 16}" y="{NOTE_Y + 56 + i * 22}" font-size="{NOTE_SIZE}" fill="{theme["ink"]}">{line}</text>'
		for i, line in enumerate(lines)
	)
	return f"""<g class="note" transform="rotate({NOTE_ANGLE} {cx} {cy})">
  <rect x="{NOTE_X}" y="{NOTE_Y}" width="{NOTE_W}" height="{NOTE_H}" fill="{theme["note"]}" filter="url(#note-shadow)" />
  <rect x="{NOTE_X}" y="{NOTE_Y}" width="{NOTE_W}" height="14" fill="{theme["note_glue"]}" opacity="0.6" />
  <text x="{NOTE_X + 16}" y="{NOTE_Y + 32}" font-size="12" fill="{theme["muted"]}" letter-spacing="1">{NOTE_LABEL}</text>
  {body}
</g>"""


def build_header(theme: dict, font_b64: str, font: TTFont, note_text: str) -> str:
	name_w = text_width(font, NAME, NAME_SIZE)
	hl_start = text_width(font, ROLE[: ROLE.index(HIGHLIGHT)], ROLE_SIZE)
	hl_w = text_width(font, HIGHLIGHT, ROLE_SIZE)

	cx, cy = CARD_X + CARD_W / 2, CARD_Y + CARD_H / 2
	lines = "".join(
		f'<line x1="{CARD_X}" y1="{y}" x2="{CARD_X + CARD_W}" y2="{y}" />'
		for y in range(LINE_START, CARD_Y + CARD_H - 10, LINE_GAP)
	)
	tape_colors = [theme["tape_a"], theme["tape_b"]]
	tapes = "".join(
		tape(x, y, w, angle, tape_colors[i], theme["tape_opacity"], f"tape-{i}")
		for i, (x, y, w, angle) in enumerate(TAPES)
	)
	css = f""".lines line {{ stroke: {theme["lines"]}; stroke-width: 1; }}
.card, .tape, .wipe, .hl, .note {{ transform-box: fill-box; }}
.card {{ transform-origin: center; animation: settle 0.6s cubic-bezier(0.2, 0.8, 0.2, 1) both; }}
.tape {{ transform-origin: center; animation: stick 0.35s cubic-bezier(0.3, 1.4, 0.5, 1) both; }}
.tape-0 {{ animation-delay: 0.45s; }}
.tape-1 {{ animation-delay: 0.6s; }}
.wipe {{ transform-origin: left center; animation: wipe 0.9s cubic-bezier(0.5, 0, 0.3, 1) 0.75s both; }}
.pen {{ stroke-dasharray: 1; stroke-dashoffset: 0; animation: draw 0.6s ease-out 1.55s both; }}
.role {{ animation: fade 0.5s ease-out 1.85s both; }}
.hl {{ transform-origin: left center; animation: swipe 0.4s ease-out 2.3s both; }}
.place {{ animation: fade 0.5s ease-out 2.4s both; }}
.note > * {{ animation: fade 0.45s ease-out 2.7s both; }}
@keyframes settle {{ from {{ opacity: 0; transform: translateY(8px) scale(0.985); }} }}
@keyframes stick {{ from {{ opacity: 0; transform: scale(1.25) rotate(-4deg); }} }}
@keyframes wipe {{ from {{ transform: scaleX(0); }} }}
@keyframes draw {{ from {{ stroke-dashoffset: 1; }} }}
@keyframes fade {{ from {{ opacity: 0; transform: translateY(4px); }} }}
@keyframes swipe {{ from {{ transform: scaleX(0); }} }}
@media (prefers-reduced-motion: reduce) {{
  *, *::before, *::after {{ animation: none !important; }}
}}"""

	return (
		svg_open(VIEW_W, VIEW_H, f"{NAME}, {ROLE.lower()}{TAGS}. Currently: {note_text}", font_b64, theme, css)
		+ f"""<defs>
<mask id="reveal">
  <rect class="wipe" x="{TEXT_X - 6}" y="{NAME_Y - NAME_SIZE}" width="{name_w + 16:.1f}" height="{NAME_SIZE * 1.4:.1f}" fill="#fff" />
</mask>
</defs>

<g transform="rotate(-0.8 {cx} {cy})">
<g class="card">
  <rect x="{CARD_X}" y="{CARD_Y}" width="{CARD_W}" height="{CARD_H}" rx="6" fill="{theme["paper"]}" filter="url(#shadow)" />
  <g class="lines">{lines}</g>
  <line x1="{CARD_X + 78}" y1="{CARD_Y}" x2="{CARD_X + 78}" y2="{CARD_Y + CARD_H}" stroke="{theme["margin"]}" stroke-width="1.5" opacity="0.7" />

  <text x="{TEXT_X}" y="{NAME_Y}" font-size="{NAME_SIZE}" fill="{theme["ink"]}" mask="url(#reveal)">{NAME}</text>
  <path class="pen" pathLength="1" d="{squiggle(TEXT_X + 2, TEXT_X + name_w - 2, NAME_Y + 15)}" fill="none" stroke="{theme["pen"]}" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round" />

  <g class="role">
    <rect class="hl" x="{TEXT_X + hl_start - 3:.1f}" y="{ROLE_Y - ROLE_SIZE * 0.72:.1f}" width="{hl_w + 6:.1f}" height="{ROLE_SIZE * 0.9:.1f}" rx="3" fill="{theme["highlight"]}" opacity="0.85" />
    <text x="{TEXT_X}" y="{ROLE_Y}" font-size="{ROLE_SIZE}" fill="{theme["graphite"]}">{ROLE}<tspan fill="{theme["muted"]}">{TAGS}</tspan></text>
  </g>

  <text class="place" x="{TEXT_X}" y="{PLACE_Y}" font-size="{PLACE_SIZE}" fill="{theme["muted"]}">{PLACE}</text>
</g>
{tapes}
{sticky_note(theme, font, note_text)}
</g>
</svg>
"""
	)


def build_card(theme: dict, font_b64: str, font: TTFont, card: dict) -> str:
	cx, cy = C_X + C_W / 2, C_Y + C_H / 2
	title_y = C_Y + 58
	header_line = C_Y + 72
	rules = [header_line + 28 * i for i in range(1, 5)]  # 126, 154, 182, 210
	lines = "".join(
		f'<line x1="{C_X}" y1="{y}" x2="{C_X + C_W}" y2="{y}" />' for y in rules
	)
	desc = "".join(
		f'<text x="{C_TEXT_X}" y="{rules[i] - 4}" font-size="15" fill="{theme["graphite"]}">{line}</text>'
		for i, line in enumerate(card["lines"])
	)
	chip_w = text_width(font, card["chip"], CHIP_SIZE)
	# Centered between the last two ruled lines (the chip box is 22px tall, text baseline
	# sits 16px below its top), with the right gap matching the bottom gap
	chip_top = (rules[2] + rules[3]) / 2 - 11
	chip_y = chip_top + 16
	chip_gap = C_Y + C_H - (chip_top + 22)
	chip_x = C_X + C_W - chip_gap - CHIP_PAD - chip_w
	css = f".lines line {{ stroke: {theme['card_lines']}; stroke-width: 1; }}"
	return (
		svg_open(C_VIEW_W, C_VIEW_H, card["alt"], font_b64, theme, css)
		+ f"""<g transform="rotate({card["tilt"]} {cx} {cy})">
  <rect x="{C_X}" y="{C_Y}" width="{C_W}" height="{C_H}" rx="5" fill="{theme["paper"]}" filter="url(#shadow)" />
  <line x1="{C_X}" y1="{header_line}" x2="{C_X + C_W}" y2="{header_line}" stroke="{theme["margin"]}" stroke-width="1.5" opacity="0.8" />
  <g class="lines">{lines}</g>
  <text x="{C_TEXT_X}" y="{title_y}" font-size="30" fill="{theme["ink"]}">{card["title"]}</text>
  {desc}
  <text x="{C_TEXT_X}" y="{rules[2] - 4}" font-size="13" fill="{theme["muted"]}">{card["tech"]}</text>
  <rect x="{chip_x - CHIP_PAD:.1f}" y="{chip_top:.0f}" width="{chip_w + 2 * CHIP_PAD:.1f}" height="22" rx="4" fill="{theme[card["chip_color"]]}" />
  <text x="{chip_x:.1f}" y="{chip_y:.0f}" font-size="{CHIP_SIZE}" fill="{theme["chip_text"]}">{card["chip"]}</text>
  {tape(cx, C_Y + 2, 104, card["tape_angle"], theme[card["tape"]], theme["tape_opacity"], "card-tape")}
</g>
</svg>
"""
	)


def main() -> None:
	if len(sys.argv) != 2:
		sys.exit(__doc__)
	note_text = (ROOT / "currently.txt").read_text(encoding="utf-8").strip()
	all_text = NAME + ROLE + TAGS + PLACE + NOTE_LABEL + note_text
	for card in CARDS:
		all_text += card["title"] + "".join(card["lines"]) + card["tech"] + card["chip"]
	font_b64, font = subset_font(Path(sys.argv[1]), all_text)

	out = ROOT / "assets"
	out.mkdir(exist_ok=True)
	files = {}
	for mode, theme in THEMES.items():
		files[f"header-{mode}.svg"] = build_header(theme, font_b64, font, note_text)
		for card in CARDS:
			files[f"card-{card['slug']}-{mode}.svg"] = build_card(theme, font_b64, font, card)
	for name, svg in files.items():
		path = out / name
		path.write_text(svg, encoding="utf-8", newline="\n")
		print(f"wrote assets/{name} ({path.stat().st_size // 1024} KB)")


if __name__ == "__main__":
	main()

#!/usr/bin/env python3
"""Generate a square two-letter SVG favicon. No external dependencies.

Usage:
    python favicon.py AB                      -> favicon.svg
    python favicon.py AB -o icon.svg
    python favicon.py AB --bg "#1e40af" --fg "#ffffff" --radius 12

If --bg is not given, a pleasant background color is derived from the letters,
so the same letters always produce the same icon.
"""

import argparse
import colorsys
import hashlib
import sys
from xml.sax.saxutils import escape


def color_from_text(text: str) -> str:
    """Deterministic, readable-with-white-text color from the given text."""
    digest = hashlib.md5(text.encode("utf-8")).digest()
    hue = int.from_bytes(digest[:2], "big") / 65535
    r, g, b = colorsys.hls_to_rgb(hue, 0.38, 0.65)
    return "#{:02x}{:02x}{:02x}".format(round(r * 255), round(g * 255), round(b * 255))


def build_svg(letters: str, bg: str, fg: str, radius: int, font: str) -> str:
    size = 64
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {size} {size}" width="{size}" height="{size}">
  <rect width="{size}" height="{size}" rx="{radius}" ry="{radius}" fill="{escape(bg)}"/>
  <text x="50%" y="50%" text-anchor="middle" dominant-baseline="central"
        font-family="{escape(font)}" font-size="34" font-weight="700"
        fill="{escape(fg)}">{escape(letters)}</text>
</svg>
"""


def main() -> int:
    parser = argparse.ArgumentParser(description="Create a two-letter SVG favicon.")
    parser.add_argument("letters", help="exactly two characters, e.g. JR")
    parser.add_argument("-o", "--output", default="favicon.svg", help="output file (default: favicon.svg)")
    parser.add_argument("--bg", help="background color (default: derived from letters)")
    parser.add_argument("--fg", default="#ffffff", help="text color (default: #ffffff)")
    parser.add_argument("--radius", type=int, default=12, help="corner radius, 0 for a sharp square (default: 12)")
    parser.add_argument(
        "--font",
        default="system-ui, -apple-system, 'Segoe UI', Helvetica, Arial, sans-serif",
        help="CSS font-family stack",
    )
    args = parser.parse_args()

    if len(args.letters) != 2:
        parser.error("please provide exactly two characters")

    letters = args.letters.upper()
    bg = args.bg or color_from_text(letters)

    with open(args.output, "w", encoding="utf-8") as f:
        f.write(build_svg(letters, bg, args.fg, args.radius, args.font))

    print(f"Wrote {args.output} ({letters}, background {bg})")
    return 0


if __name__ == "__main__":
    sys.exit(main())

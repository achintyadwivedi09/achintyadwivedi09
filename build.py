"""Build assets/hero.svg and check the profile repo. Usage: python build.py [--check]"""

import base64
import io
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parent
HERO = ROOT / "assets" / "hero.svg"
ART = ROOT / "assets" / "coat.png"
README = ROOT / "README.md"
MAX_FILES = 5
MAX_HERO_BYTES = 400_000

INK, COAT, TIE, BRASS, SHIRT = "#141A15", "#232D25", "#5C8A5F", "#C9A45C", "#F3E6DF"
ROLES = ["Software Engineering", "Cloud Computing", "Product Management", "Business Development"]


def data_uri(path: Path, width: int) -> str:
    """Resize the whole image (never crop: the artist watermark must stay)."""
    image = Image.open(path).convert("RGB")
    image = image.resize((width, round(image.height * width / image.width)), Image.LANCZOS)
    buffer = io.BytesIO()
    image.save(buffer, "JPEG", quality=86, optimize=True)
    return "data:image/jpeg;base64," + base64.b64encode(buffer.getvalue()).decode()


def role_lines() -> str:
    step = 3
    return "".join(
        f'<text class="role" style="animation-delay:{i * step}s" x="64" y="290">{role}</text>'
        for i, role in enumerate(ROLES)
    )


def build_svg() -> str:
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 500" role="img" aria-labelledby="t">
<title id="t">Achintya Dwivedi: Software Engineering and Cloud Computing</title>
<style>
 .serif {{ font-family: Georgia, 'Times New Roman', serif; }}
 .sans {{ font-family: 'Segoe UI', Helvetica, Arial, sans-serif; }}
 .role {{ font: italic 34px Georgia, serif; fill: {BRASS}; opacity: 0; animation: swap 12s infinite; }}
 .thread {{ stroke-dasharray: 520; stroke-dashoffset: 520; animation: draw 1.6s .3s ease-out forwards; }}
 @keyframes swap {{ 0% {{opacity:0}} 4%,22% {{opacity:1}} 26%,100% {{opacity:0}} }}
 @keyframes draw {{ to {{ stroke-dashoffset: 0 }} }}
 @media (prefers-reduced-motion: reduce) {{
  .role {{ animation: none }} .role:first-of-type {{ opacity: 1 }}
  .thread {{ animation: none; stroke-dashoffset: 0 }}
 }}
</style>
<rect width="1200" height="500" rx="24" fill="{COAT}"/>
<rect x="16" y="16" width="1168" height="468" rx="14" fill="none" stroke="{BRASS}" stroke-opacity=".45"/>
<text class="serif" x="62" y="132" font-size="82" fill="{SHIRT}">Achintya</text>
<text class="serif" x="62" y="220" font-size="82" fill="{SHIRT}">Dwivedi</text>
<g>{role_lines()}</g>
<path class="thread" d="M64 322 H584" stroke="{TIE}" stroke-width="4" fill="none"/>
<text class="sans" x="64" y="372" font-size="22" fill="{SHIRT}">B.Tech CSE (Cloud Computing), SRMIST, class of 2027</text>
<text class="sans" x="64" y="410" font-size="22" fill="{SHIRT}" fill-opacity=".7">I build full-stack, backend and cloud software.</text>
<rect x="838" y="28" width="304" height="448" rx="8" fill="{INK}" stroke="{BRASS}" stroke-width="2"/>
<image x="842" y="32" width="296" height="444" href="{data_uri(ART, 592)}"/>
</svg>
"""


def check() -> list:
    errors = []
    files = [p for p in ROOT.rglob("*") if p.is_file() and ".git" not in p.relative_to(ROOT).parts]
    if len(files) > MAX_FILES:
        errors.append(f"{len(files)} files, limit is {MAX_FILES}")
    svg = HERO.read_text(encoding="utf-8")
    try:
        ET.fromstring(svg)
    except ET.ParseError as exc:
        errors.append(f"hero.svg is not valid XML: {exc}")
    if len(svg.encode()) > MAX_HERO_BYTES:
        errors.append("hero.svg is too heavy")
    if re.search(r'href="https?:', svg):
        errors.append("hero.svg loads an external resource")
    text = README.read_text(encoding="utf-8")
    for src in re.findall(r'src="(\./[^"]+)"', text):
        if not (ROOT / src).is_file():
            errors.append(f"missing file: {src}")
    for tag in re.findall(r"<img[^>]*>", text):
        if 'alt="' not in tag:
            errors.append(f"image without alt text: {tag[:60]}")
    return errors


def main() -> int:
    if "--check" not in sys.argv:
        HERO.write_text(build_svg(), encoding="utf-8")
    errors = check()
    for error in errors:
        print("FAIL:", error)
    print("OK" if not errors else f"{len(errors)} problem(s)")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())

"""Load WebGL shader sources into the HTML script elements."""
from settings import WEB_DIR

SHADERS = (("vert", "x-shader/x-vertex"), ("frag", "x-shader/x-fragment"),
           ("sunVert", "x-shader/x-vertex"), ("sunFrag", "x-shader/x-fragment"))


def load_page_shaders(page):
    for name, kind in SHADERS:
        marker = f"<!-- NEON_SHADER:{name}:{kind} -->"
        if page.count(marker) != 1:
            raise ValueError(f"Missing or duplicate shader marker: {name}")
        source = (WEB_DIR / "shaders" / (name + ".glsl")).read_text(encoding="utf8")
        page = page.replace(marker, f'<script id="{name}" type="{kind}">{source}</script>')
    return page

"""Builds the static/animated SVG assets used by the profile README.

Run:  python3 scripts/build_assets.py
Outputs: assets/hero.svg, assets/typing-{dark,light}.svg, assets/divider.svg, assets/footer.svg

Design tokens (keep in sync with the workflow card options):
  bg #0D1117 · surface #161B22 · border #30363D · text #E6EDF3
  muted #8B949E · accent #3DDC84 · accent-2 #58A6FF
"""
from pathlib import Path
from xml.sax.saxutils import escape

BG, SURFACE, BORDER = "#0D1117", "#161B22", "#30363D"
TEXT, MUTED, ACCENT, ACCENT2 = "#E6EDF3", "#8B949E", "#3DDC84", "#58A6FF"
SANS = "'Segoe UI', -apple-system, BlinkMacSystemFont, Helvetica, Arial, sans-serif"
MONO = "ui-monospace, SFMono-Regular, 'SF Mono', Menlo, Consolas, 'Liberation Mono', monospace"

OUT = Path(__file__).resolve().parent.parent / "assets"
OUT.mkdir(exist_ok=True)


# --------------------------------------------------------------------------- hero
def hero() -> str:
    W, H = 1200, 340
    term_x, term_y, term_w, term_h = 742, 52, 400, 236
    lines = [
        ("$", "whoami", 0.6),
        ("", "forward deployed engineer (ai)", 1.1),
        ("$", "cat stack.txt", 1.7),
        ("", "langgraph  azure-openai  rag  eks", 2.2),
        ("$", "cat focus.txt", 2.8),
        ("", "llm agents  tool calling  guardrails", 3.3),
        ("", "prototype -> production", 3.5),
    ]
    term_lines = []
    y = term_y + 70
    for prompt, text, t in lines:
        colour = TEXT if prompt else MUTED
        p = f'<tspan fill="{ACCENT}">{prompt} </tspan>' if prompt else ""
        term_lines.append(
            f'<text x="{term_x + 24}" y="{y}" font-family="{MONO}" font-size="15" fill="{colour}" opacity="0" xml:space="preserve">'
            f'{p}{escape(text)}'
            f'<animate attributeName="opacity" from="0" to="1" begin="{t}s" dur="0.35s" fill="freeze"/></text>'
        )
        y += 21
    cursor_y = y - 15
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="M Bhanu Uday — Forward Deployed Engineer, AI">
  <title>M Bhanu Uday — Forward Deployed Engineer, AI</title>
  <defs>
    <radialGradient id="glowA" cx="18%" cy="20%" r="55%">
      <stop offset="0" stop-color="{ACCENT}" stop-opacity="0.20"/>
      <stop offset="1" stop-color="{ACCENT}" stop-opacity="0"/>
    </radialGradient>
    <radialGradient id="glowB" cx="88%" cy="95%" r="50%">
      <stop offset="0" stop-color="{ACCENT2}" stop-opacity="0.18"/>
      <stop offset="1" stop-color="{ACCENT2}" stop-opacity="0"/>
    </radialGradient>
    <linearGradient id="bar" x1="0" x2="1">
      <stop offset="0" stop-color="{ACCENT}"/>
      <stop offset="1" stop-color="{ACCENT2}"/>
    </linearGradient>
    <pattern id="grid" width="32" height="32" patternUnits="userSpaceOnUse">
      <path d="M32 0H0V32" fill="none" stroke="{SURFACE}" stroke-width="1"/>
    </pattern>
    <clipPath id="frame"><rect width="{W}" height="{H}" rx="18"/></clipPath>
  </defs>
  <g clip-path="url(#frame)">
    <rect width="{W}" height="{H}" fill="{BG}"/>
    <rect width="{W}" height="{H}" fill="url(#grid)"/>
    <rect width="{W}" height="{H}" fill="url(#glowA)">
      <animate attributeName="opacity" values="0.75;1;0.75" dur="7s" repeatCount="indefinite"/>
    </rect>
    <rect width="{W}" height="{H}" fill="url(#glowB)"/>
  </g>
  <rect x="0.5" y="0.5" width="{W-1}" height="{H-1}" rx="18" fill="none" stroke="{BORDER}"/>

  <text x="64" y="104" font-family="{MONO}" font-size="16" fill="{ACCENT}" letter-spacing="1">// forward deployed engineer · ai</text>
  <text x="60" y="176" font-family="{SANS}" font-size="66" font-weight="700" fill="{TEXT}" letter-spacing="-1">Bhanu Uday</text>
  <text x="64" y="220" font-family="{SANS}" font-size="22" fill="{MUTED}">Agentic AI  ·  LLM workflows  ·  Production deployments</text>
  <rect x="64" y="248" width="132" height="4" rx="2" fill="url(#bar)">
    <animate attributeName="width" values="132;188;132" dur="6s" repeatCount="indefinite"/>
  </rect>

  <g>
    <rect x="{term_x}" y="{term_y}" width="{term_w}" height="{term_h}" rx="12" fill="{SURFACE}" fill-opacity="0.92" stroke="{BORDER}"/>
    <path d="M{term_x} {term_y+38}H{term_x+term_w}" stroke="{BORDER}"/>
    <circle cx="{term_x+22}" cy="{term_y+19}" r="5.5" fill="#FF5F57"/>
    <circle cx="{term_x+40}" cy="{term_y+19}" r="5.5" fill="#FEBC2E"/>
    <circle cx="{term_x+58}" cy="{term_y+19}" r="5.5" fill="#28C840"/>
    <text x="{term_x+term_w/2}" y="{term_y+24}" text-anchor="middle" font-family="{MONO}" font-size="12" fill="{MUTED}">~/bhanu-uday09</text>
    {"".join(term_lines)}
    <text x="{term_x+24}" y="{cursor_y + 21}" font-family="{MONO}" font-size="15" fill="{ACCENT}" opacity="0">$
      <animate attributeName="opacity" from="0" to="1" begin="3.9s" dur="0.2s" fill="freeze"/>
    </text>
    <rect x="{term_x+40}" y="{cursor_y + 8}" width="9" height="17" fill="{ACCENT}" opacity="0">
      <animate attributeName="opacity" values="0;1;1;0" keyTimes="0;0.01;0.5;0.51" dur="1s" begin="3.9s" repeatCount="indefinite"/>
    </rect>
  </g>
</svg>
'''


# ------------------------------------------------------------------------- typing
def typing(fg: str = TEXT, cursor_col: str = ACCENT) -> str:
    """Typewriter effect in pure CSS (steps()), so the file stays tiny."""
    lines = [
        "Shipping agentic AI into enterprise production",
        "Building LLM workflows with LangGraph & Azure OpenAI",
        "RAG, tool calling, structured outputs & guardrails",
        "Deploying to production on Docker + AWS EKS",
    ]
    W, H, FS = 900, 44, 20
    CW = FS * 0.6  # monospace advance
    TYPE, HOLD, ERASE, GAP = 0.055, 1.9, 0.022, 0.35
    slots, t = [], 0.0
    for line in lines:
        n = len(line)
        a = t; b = a + n * TYPE; c = b + HOLD; d = c + n * ERASE; t = d + GAP
        slots.append((a, b, c, d))
    T = t
    pc = lambda x: f"{x / T * 100:.3f}%"
    css, body = [], []
    for i, (line, (a, b, c, d)) in enumerate(zip(lines, slots)):
        n = len(line); x0 = (W - n * CW) / 2; wpx = n * CW
        css.append(
            f"@keyframes t{i}{{0%,{pc(a)}{{clip-path:inset(0 100% 0 0);animation-timing-function:steps({n},end)}}"
            f"{pc(b)},{pc(c)}{{clip-path:inset(0 0 0 0);animation-timing-function:steps({n},end)}}"
            f"{pc(d)},100%{{clip-path:inset(0 100% 0 0)}}}}"
            f".t{i}{{animation:t{i} {T:.2f}s infinite}}"
            f"@keyframes c{i}{{{'' if i == 0 else '0%{opacity:0;animation-timing-function:steps(1,end)}'}{pc(a)}{{opacity:1;transform:translateX({x0:.1f}px);animation-timing-function:steps({n},end)}}"
            f"{pc(b)},{pc(c)}{{opacity:1;transform:translateX({x0 + wpx:.1f}px);animation-timing-function:steps({n},end)}}"
            f"{pc(d)}{{opacity:1;transform:translateX({x0:.1f}px)}}{pc(d + 0.001)},100%{{opacity:0}}}}"
            f".c{i}{{opacity:0;animation:c{i} {T:.2f}s infinite}}")
        clip0 = "clip-path:inset(0 100% 0 0)" if i else ""
        body.append(f'<text class="t{i}" x="{x0:.1f}" y="29" style="{clip0}" xml:space="preserve">{escape(line)}</text>'
                    f'<g class="c{i}"><rect class="blink" x="2" y="10" width="3" height="24" rx="1"/></g>')
    css.append(f"text{{font-family:{MONO};font-size:{FS}px;fill:{fg}}}rect{{fill:{cursor_col}}}"
               ".blink{animation:b .9s steps(1) infinite}@keyframes b{50%{opacity:0}}")
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="{escape(' / '.join(lines))}">
  <title>{escape(' · '.join(lines))}</title>
  <style>{"".join(css)}</style>
  {"".join(body)}
</svg>
'''


# ------------------------------------------------------------------- divider/footer
def divider() -> str:
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 12" width="1200" height="12" role="presentation">
  <defs><linearGradient id="g" x1="0" x2="1">
    <stop offset="0" stop-color="{ACCENT}" stop-opacity="0"/>
    <stop offset="0.5" stop-color="{ACCENT}" stop-opacity="0.9"/>
    <stop offset="1" stop-color="{ACCENT2}" stop-opacity="0"/>
  </linearGradient></defs>
  <rect x="0" y="5" width="1200" height="2" rx="1" fill="url(#g)"/>
  <circle cx="600" cy="6" r="4" fill="{BG}" stroke="{ACCENT}" stroke-width="2"/>
</svg>
'''


def footer() -> str:
    W, H = 1200, 120
    wave1 = "M0 70 C 200 30, 400 110, 600 70 S 1000 30, 1200 70 V120 H0Z"
    wave2 = "M0 85 C 220 55, 380 120, 620 85 S 980 55, 1200 90 V120 H0Z"
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="presentation">
  <defs><linearGradient id="f" x1="0" x2="1">
    <stop offset="0" stop-color="{ACCENT}"/><stop offset="1" stop-color="{ACCENT2}"/>
  </linearGradient></defs>
  <path d="{wave1}" fill="url(#f)" opacity="0.18">
    <animate attributeName="d" dur="9s" repeatCount="indefinite"
      values="{wave1};M0 75 C 200 105, 400 35, 600 75 S 1000 105, 1200 65 V120 H0Z;{wave1}"/>
  </path>
  <path d="{wave2}" fill="url(#f)" opacity="0.35"/>
  <text x="600" y="24" text-anchor="middle" font-family="{MONO}" font-size="13" fill="{MUTED}">thanks for stopping by</text>
</svg>
'''


if __name__ == "__main__":
    for name, fn in [("hero", hero), ("typing-dark", typing),
                     ("typing-light", lambda: typing("#1F2328", "#1A7F37")),
                     ("divider", divider), ("footer", footer)]:
        (OUT / f"{name}.svg").write_text(fn(), encoding="utf-8")
        print("wrote", OUT / f"{name}.svg")

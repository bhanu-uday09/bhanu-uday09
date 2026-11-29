"""Renders a contribution-activity area chart (last 12 months, weekly) as SVG.

Runs inside GitHub Actions:  python3 scripts/activity_graph.py <login> <out.svg>
Needs env GITHUB_TOKEN. Uses only the standard library.
Pass --demo instead of a login to render with sample data (for local previews).
"""
import json, os, sys, urllib.request
from datetime import date

BG, BORDER, TEXT, MUTED, ACCENT, ACCENT2, GRID = (
    "#0D1117", "#30363D", "#E6EDF3", "#8B949E", "#3DDC84", "#58A6FF", "#21262D")
SANS = "'Segoe UI', -apple-system, Helvetica, Arial, sans-serif"

QUERY = """query($login:String!){ user(login:$login){ contributionsCollection{
  contributionCalendar{ totalContributions weeks{ contributionDays{ date contributionCount }}}}}}"""


def fetch(login: str):
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": QUERY, "variables": {"login": login}}).encode(),
        headers={"Authorization": f"bearer {os.environ['GITHUB_TOKEN']}",
                 "Content-Type": "application/json", "User-Agent": "profile-activity-graph"})
    with urllib.request.urlopen(req, timeout=30) as r:
        data = json.load(r)
    if "errors" in data:
        raise SystemExit(f"GraphQL error: {data['errors']}")
    cal = data["data"]["user"]["contributionsCollection"]["contributionCalendar"]
    weeks = []
    for w in cal["weeks"]:
        days = w["contributionDays"]
        weeks.append((days[0]["date"], sum(d["contributionCount"] for d in days)))
    return weeks, cal["totalContributions"]


def demo():
    import math, datetime as dt
    start = date.today() - dt.timedelta(weeks=52)
    weeks = [((start + dt.timedelta(weeks=i)).isoformat(),
              max(0, int(9 + 8 * math.sin(i / 4) + (i % 5) * 2))) for i in range(53)]
    return weeks, sum(v for _, v in weeks)


def smooth_path(pts):
    """Catmull-Rom → cubic Bézier, clamped so the curve never dips below the baseline."""
    d = f"M{pts[0][0]:.1f},{pts[0][1]:.1f}"
    for i in range(len(pts) - 1):
        p0 = pts[i - 1] if i else pts[i]
        p1, p2 = pts[i], pts[i + 1]
        p3 = pts[i + 2] if i + 2 < len(pts) else p2
        c1 = (p1[0] + (p2[0] - p0[0]) / 6, p1[1] + (p2[1] - p0[1]) / 6)
        c2 = (p2[0] - (p3[0] - p1[0]) / 6, p2[1] - (p3[1] - p1[1]) / 6)
        lo = max(p1[1], p2[1])
        c1 = (c1[0], min(c1[1], lo)); c2 = (c2[0], min(c2[1], lo))
        d += f" C{c1[0]:.1f},{c1[1]:.1f} {c2[0]:.1f},{c2[1]:.1f} {p2[0]:.1f},{p2[1]:.1f}"
    return d


def render(weeks, total, login):
    W, H = 1200, 340
    L, R, T, B = 70, 40, 78, 52
    pw, ph = W - L - R, H - T - B
    vals = [v for _, v in weeks]
    peak = max(vals) or 1
    nice = next(n for n in (4, 8, 12, 20, 40, 60, 100, 200, 400, 1000, 10**9) if n >= peak)
    xs = [L + i * pw / (len(vals) - 1) for i in range(len(vals))]
    pts = [(x, T + ph - v / nice * ph) for x, v in zip(xs, vals)]
    line = smooth_path(pts)
    area = f"{line} L{xs[-1]:.1f},{T + ph} L{xs[0]:.1f},{T + ph} Z"

    grid = []
    for k in range(5):
        y = T + ph - k * ph / 4
        grid.append(f'<path d="M{L} {y:.1f}H{W - R}" stroke="{GRID}" stroke-dasharray="{"" if k == 0 else "3 5"}"/>'
                    f'<text x="{L - 14}" y="{y + 4:.1f}" text-anchor="end" font-size="12" fill="{MUTED}">{int(nice * k / 4)}</text>')
    months, seen = [], None
    for (d, _), x in zip(weeks, xs):
        m = date.fromisoformat(d).strftime("%b")
        if m != seen:
            if seen is not None:
                months.append(f'<text x="{x:.1f}" y="{H - 22}" text-anchor="middle" font-size="12" fill="{MUTED}">{m}</text>')
            seen = m
    dots = "".join(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="2.6" fill="{BG}" stroke="{ACCENT}" stroke-width="1.6"/>'
                   for x, y in pts)
    best_i = max(range(len(vals)), key=vals.__getitem__)
    peak_mark = "" if not vals[best_i] else (
        f'<circle cx="{pts[best_i][0]:.1f}" cy="{pts[best_i][1]:.1f}" r="5" fill="{ACCENT}"/>'
        f'<text x="{pts[best_i][0]:.1f}" y="{pts[best_i][1] - 12:.1f}" text-anchor="middle" font-size="12" fill="{TEXT}">'
        f'{vals[best_i]}</text>')
    empty = "" if total else (
        f'<text x="{W / 2}" y="{T + ph / 2}" text-anchor="middle" font-size="15" fill="{MUTED}">'
        f'No public contributions in the last 12 months yet.</text>')
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" font-family="{SANS}" role="img" aria-label="Contribution activity for {login}">
  <title>{login} · contribution activity · last 12 months</title>
  <defs>
    <linearGradient id="fill" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0" stop-color="{ACCENT}" stop-opacity="0.35"/><stop offset="1" stop-color="{ACCENT}" stop-opacity="0"/>
    </linearGradient>
    <linearGradient id="stroke" x1="0" x2="1">
      <stop offset="0" stop-color="{ACCENT}"/><stop offset="1" stop-color="{ACCENT2}"/>
    </linearGradient>
    <clipPath id="reveal"><rect x="0" y="0" height="{H}" width="{W}">
      <animate attributeName="width" values="0;{W}" dur="1.6s" fill="freeze"/>
    </rect></clipPath>
  </defs>
  <rect x="0.5" y="0.5" width="{W - 1}" height="{H - 1}" rx="12" fill="{BG}" stroke="{BORDER}"/>
  <text x="{L - 40}" y="42" font-size="20" font-weight="600" fill="{ACCENT}">Contribution activity</text>
  <text x="{W - R}" y="42" text-anchor="end" font-size="13" fill="{MUTED}">{total} contributions · last 12 months · weekly</text>
  {"".join(grid)}
  {"".join(months)}
  <g clip-path="url(#reveal)">
    <path d="{area}" fill="url(#fill)"/>
    <path d="{line}" fill="none" stroke="url(#stroke)" stroke-width="2.5" stroke-linejoin="round"/>
    {dots}{peak_mark}
  </g>
  {empty}
</svg>
'''


if __name__ == "__main__":
    who, out = sys.argv[1], sys.argv[2]
    weeks, total = demo() if who == "--demo" else fetch(who)
    os.makedirs(os.path.dirname(out) or ".", exist_ok=True)
    with open(out, "w", encoding="utf-8") as f:
        f.write(render(weeks, total, "demo" if who == "--demo" else who))
    print(f"wrote {out} ({total} contributions)")

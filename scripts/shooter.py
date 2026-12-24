#!/usr/bin/env python3
"""Generate SVG space shooter dari grafik kontribusi GitHub."""
import json, os, random, sys, urllib.request

USER = os.environ.get("GH_USER", "fairuzardion")
OUT = os.environ.get("OUT", "assets/space-shooter.svg")
DUR = 30
COLORS = {"NONE": "#161b22", "FIRST_QUARTILE": "#0e4429", "SECOND_QUARTILE": "#006d32",
          "THIRD_QUARTILE": "#26a641", "FOURTH_QUARTILE": "#39d353"}


def fetch():
    query = """query($u:String!){user(login:$u){contributionsCollection{contributionCalendar{
      weeks{contributionDays{weekday contributionLevel}}}}}}"""
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        json.dumps({"query": query, "variables": {"u": USER}}).encode(),
        {"Authorization": "bearer " + os.environ["GITHUB_TOKEN"]})
    data = json.load(urllib.request.urlopen(req, timeout=30))
    if "errors" in data:
        sys.exit(str(data["errors"]))
    return data["data"]["user"]["contributionsCollection"]["contributionCalendar"]["weeks"]


def demo():
    return [{"contributionDays": [{"weekday": d, "contributionLevel":
             random.choice(list(COLORS))} for d in range(7)]} for _ in range(53)]


def anim(attr, values, times):
    v = ";".join(str(x) for x in values)
    t = ";".join(f"{x:.4f}" for x in times)
    return (f'<animate attributeName="{attr}" dur="{DUR}s" repeatCount="indefinite" '
            f'values="{v}" keyTimes="{t}"/>')


def build(weeks):
    random.seed(7)
    weeks = weeks[-53:]
    empty, fx, cols = [], [], []
    for w, week in enumerate(weeks):
        x, green = 80 + 14 * w, []
        for day in week["contributionDays"]:
            y = 54 + 14 * day["weekday"]
            color = COLORS[day["contributionLevel"]]
            if day["contributionLevel"] == "NONE":
                empty.append(f'<rect x="{x}" y="{y}" width="11" height="11" rx="2" fill="{color}"/>')
            else:
                green.append((y, color))
        if green:
            cols.append((x, green))

    # Waktu tembak dibagi rata, jadi tetap muat sebanyak apa pun ijonya
    slot = 0.72 / max(len(cols), 1)
    ship_v, ship_t = [f"{cols[0][0] + 5.5 if cols else 450} 0"], [0]
    tilt_v, tilt_t, hud, score = [0], [0], [(0, 0)], 0
    for i, (x, green) in enumerate(cols):
        start = 0.03 + i * slot
        fire, end = start + 0.55 * slot, start + 0.95 * slot
        prev = float(ship_v[-1].split()[0])
        lean = max(-22, min(22, (x + 5.5 - prev) * 1.2))
        left = ship_t[-1]
        tilt_v += [0, round(lean, 1), 0]
        tilt_t += [left, (left + fire) / 2, fire]
        ship_v += [f"{x + 5.5} 0", f"{x + 5.5} 0"]
        ship_t += [fire, fire + 0.08 * slot]
        score += len(green) * 100
        hud.append((fire + 0.4 * slot, score))
        top = min(y for y, _ in green)
        for dx in (1, 8):
            fx.append(f'<rect x="{x + dx}" y="190" width="2.5" height="18" rx="1.2" fill="url(#bolt)" opacity="0">'
                      + anim("y", [190, 190, top, top], [0, fire, end, 1])
                      + anim("opacity", [0, 0, 1, 1, 0, 0], [0, fire, fire, end, end + .003, 1])
                      + '</rect>')
        fx.append(f'<circle cx="{x + 5.5}" cy="200" r="7" fill="#a5d6ff" opacity="0">'
                  + anim("opacity", [0, 0, .9, 0, 0], [0, fire, fire, fire + .006, 1])
                  + '</circle>')
        for y, color in green:
            hit = fire + (end - fire) * (196 - y) / (196 - top)
            fx.append(f'<rect x="{x}" y="{y}" width="11" height="11" rx="2" fill="{color}">'
                      + anim("opacity", [1, 1, 0, 0, 1, 1], [0, hit, hit + .004, .93, .96, 1])
                      + '</rect>')
            cx, cy = x + 5.5, y + 5.5
            for _ in range(4):
                dx, dy = random.randint(-22, 22), random.randint(-22, 22)
                t = [0, hit, hit + .03, 1]
                fx.append(f'<circle cx="{cx}" cy="{cy}" r="1.8" fill="{color}" opacity="0">'
                          + anim("cx", [cx, cx, cx + dx, cx + dx], t)
                          + anim("cy", [cy, cy, cy + dy, cy + dy], t)
                          + anim("opacity", [0, 0, 1, 0, 0], [0, hit, hit, hit + .03, 1])
                          + '</circle>')

    ship_v += ["450 0", "450 0", ship_v[0]]
    tilt_t += [ship_t[-1], .80, .91, .955, 1]
    tilt_v += [0, 0, 0, -20, 0]
    ship_t += [.80, .91, 1]
    splines = ";".join([".4 0 .2 1"] * (len(ship_v) - 1))

    scores = ""
    for i, (t, val) in enumerate(hud):
        nxt = hud[i + 1][0] if i + 1 < len(hud) else .97
        scores += (f'<text x="860" y="34" text-anchor="end" style="fill:#ffd866" opacity="0">SCORE {val:06d}'
                   f'<animate attributeName="opacity" dur="{DUR}s" repeatCount="indefinite" calcMode="discrete" '
                   f'values="0;1;0" keyTimes="0;{t:.4f};{nxt:.4f}"/></text>')

    stars = ""
    for n, r, op, dur in ((40, .7, .35, 18), (22, 1.1, .55, 11), (10, 1.5, .8, 6)):
        dots = ""
        for _ in range(n):
            sx, sy = random.randint(10, 890), random.randint(0, 259)
            dots += f'<circle cx="{sx}" cy="{sy - 260}" r="{r}"/><circle cx="{sx}" cy="{sy}" r="{r}"/>'
        stars += (f'<g fill="#c9d1d9" opacity="{op}">{dots}<animateTransform attributeName="transform" '
                  f'type="translate" from="0 0" to="0 260" dur="{dur}s" repeatCount="indefinite"/></g>')

    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 900 260" width="900" height="260" role="img" aria-label="Contribution space shooter {USER}">
<style>text{{font-family:ui-monospace,Menlo,Consolas,monospace;fill:#7d8590;font-size:14px}}</style>
<defs><linearGradient id="bolt" x1="0" x2="0" y1="0" y2="1"><stop stop-color="#fff"/><stop offset=".3" stop-color="#58a6ff"/><stop offset="1" stop-color="#58a6ff" stop-opacity="0"/></linearGradient>
<radialGradient id="glow"><stop stop-color="#58a6ff" stop-opacity=".45"/><stop offset="1" stop-color="#58a6ff" stop-opacity="0"/></radialGradient>
<clipPath id="f"><rect x="2" y="2" width="896" height="256" rx="15"/></clipPath></defs>
<rect x="1" y="1" width="898" height="258" rx="16" fill="#0d1117" stroke="#30363d"/>
<g clip-path="url(#f)">{stars}</g>
<text x="40" y="34">Contributions, last 12 months</text>
{"".join(empty)}{"".join(fx)}
<text x="450" y="178" text-anchor="middle" style="fill:#39d353;font-size:15px" opacity="0">github.com/{USER}{anim("opacity", [0, 0, 1, 1, 0, 0], [0, .77, .80, .90, .93, 1])}</text>
{scores}
<text x="450" y="205" text-anchor="middle" style="fill:#ffd866;font-size:18px;font-weight:bold" opacity="0">STAGE CLEAR!{anim("opacity", [0, 0, 1, 0, 1, 0, 1, 0, 0], [0, .76, .78, .80, .82, .84, .86, .90, 1])}</text>
<g><animateTransform attributeName="transform" type="translate" dur="{DUR}s" repeatCount="indefinite" values="{";".join(ship_v)}" keyTimes="{";".join(f"{t:.4f}" for t in ship_t)}" calcMode="spline" keySplines="{splines}"/>
<g><animateTransform attributeName="transform" type="translate" dur="1.6s" repeatCount="indefinite" values="0 0;0 -3;0 0;0 2;0 0" calcMode="spline" keySplines=".4 0 .6 1;.4 0 .6 1;.4 0 .6 1;.4 0 .6 1"/>
<g transform="translate(0 216)"><g><animateTransform attributeName="transform" type="rotate" dur="{DUR}s" repeatCount="indefinite" values="{";".join(map(str, tilt_v))}" keyTimes="{";".join(f"{t:.4f}" for t in tilt_t)}"/>
<g transform="translate(0 -216)">
<circle cy="218" r="32" fill="url(#glow)"><animate attributeName="r" values="28;34;28" dur="1.2s" repeatCount="indefinite"/></circle>
<g fill="#f0883e"><path d="M-9 230Q-6 250 -3 230Z"/><path d="M3 230Q6 250 9 230Z"/><animate attributeName="opacity" values="1;.5;1" dur=".18s" repeatCount="indefinite"/></g>
<g fill="#ffd866"><path d="M-7.5 230Q-6 241 -4.5 230Z"/><path d="M4.5 230Q6 241 7.5 230Z"/></g>
<path d="M-6 210L-22 228L-22 234L-7 229ZM6 210L22 228L22 234L7 229Z" fill="#1f6feb" stroke="#79c0ff" stroke-width=".8"/>
<path d="M-22 219h2.5v10h-2.5zM19.5 219h2.5v10h-2.5z" fill="#8b949e"/>
<path d="M0 194C5 201 8 212 9 222L11 231L4 229L0 233L-4 229L-11 231L-9 222C-8 212 -5 201 0 194Z" fill="#c9d1d9"/>
<path d="M0 194C5 201 8 212 9 222L11 231L4 229L0 233Z" fill="#8b949e"/>
<ellipse cy="212" rx="3.2" ry="7" fill="#58a6ff"/><ellipse cx="-1" cy="209" rx="1" ry="2.5" fill="#fff"/>
<circle cx="-21" cy="232" r="1.8" fill="#f85149"><animate attributeName="opacity" values="1;0;1" dur=".8s" repeatCount="indefinite"/></circle>
<circle cx="21" cy="232" r="1.8" fill="#3fb950"><animate attributeName="opacity" values="0;1;0" dur=".8s" repeatCount="indefinite"/></circle>
</g></g></g></g></g></svg>
'''


if __name__ == "__main__":
    svg = build(demo() if "--demo" in sys.argv else fetch())
    os.makedirs(os.path.dirname(OUT) or ".", exist_ok=True)
    with open(OUT, "w") as f:
        f.write(svg)

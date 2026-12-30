"""Night-city SVG drawings. Every function returns a complete SVG document."""
import random
from xml.sax.saxutils import escape

FG, MUTED, WARM, COOL = "#F4F6FF", "#A9B4D6", "#FFC878", "#8FB8FF"
TOWER, TOWER_EDGE, DARK_WINDOW = "#1B2547", "#34427A", "#2A3763"
SANS = "-apple-system,BlinkMacSystemFont,'Segoe UI',Helvetica,Arial,sans-serif"
MATH = "'Cambria Math','STIX Two Math',Cambria,Georgia,serif"
STYLE = (
    ".tw{animation:tw 5s ease-in-out infinite}.pulse{animation:tw 3.5s ease-in-out infinite}"
    "@keyframes tw{0%,100%{opacity:1}50%{opacity:.45}}"
    "@media (prefers-reduced-motion:reduce){.tw,.pulse{animation:none}}"
)


def _sub(content):
    return content.replace("ℒ_data", 'ℒ<tspan font-size="65%" baseline-shift="sub">data</tspan>')


def _text(x, y, content, size=22, fill=FG, font=SANS, weight=400, anchor="start"):
    return (f'<text x="{x}" y="{y}" font-family="{font}" font-size="{size}" font-weight="{weight}" '
            f'text-anchor="{anchor}" fill="{fill}">{_sub(escape(str(content)))}</text>')


def _document(width, height, title, body):
    rng = random.Random(width * height)
    sky = "".join(
        f'<circle cx="{rng.randrange(10, width - 10)}" cy="{rng.randrange(8, height // 2)}" '
        f'r="{rng.choice((1, 1, 1.6))}" fill="{FG}" opacity="{rng.choice((.25, .4, .6))}"/>'
        for _ in range(width // 16))
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
        f'viewBox="0 0 {width} {height}" role="img">\n<title>{escape(title)}</title>\n<style>{STYLE}</style>\n'
        '<defs><linearGradient id="sky" x1="0" y1="0" x2="0" y2="1">'
        '<stop offset="0" stop-color="#070B1C"/><stop offset=".65" stop-color="#121C45"/>'
        '<stop offset="1" stop-color="#2A2F63"/></linearGradient></defs>\n'
        f'<rect width="{width}" height="{height}" rx="20" fill="url(#sky)"/>\n{sky}\n{body}\n</svg>\n')


def _node(x, y, r=7, fill=COOL, delay=0):
    return (f'<g class="pulse" style="animation-delay:{delay}s"><circle cx="{x}" cy="{y}" r="{r * 2}" '
            f'fill="{fill}" opacity=".18"/><circle cx="{x}" cy="{y}" r="{r}" fill="{fill}"/></g>')


def _edge(a, b, width=1.5, opacity=.35):
    return (f'<line x1="{a[0]}" y1="{a[1]}" x2="{b[0]}" y2="{b[1]}" stroke="{COOL}" '
            f'stroke-width="{width}" opacity="{opacity}"/>')


def hero() -> str:
    layers = [[(690, 80), (690, 150), (690, 220)], [(810, 50), (810, 118), (810, 186), (810, 254)],
              [(930, 50), (930, 118), (930, 186), (930, 254)], [(1050, 115), (1050, 185)], [(1140, 150)]]
    body = [_edge(a, b) for left, right in zip(layers, layers[1:]) for a in left for b in right]
    body += [_node(x, y, fill=WARM if i == 4 else COOL, delay=i * .5)
             for i, layer in enumerate(layers) for x, y in layer]
    rng = random.Random(7)
    x = 0
    while x < 1200:
        w, h = rng.randrange(34, 70), rng.randrange(36, 118)
        w = min(w, 1200 - x)
        body.append(f'<rect x="{x}" y="{420 - h}" width="{w}" height="{h}" fill="#0B1029"/>')
        body += [f'<rect class="tw" style="animation-delay:{rng.random() * 5:.1f}s" x="{wx}" y="{wy}" '
                 f'width="6" height="8" fill="{WARM}" opacity=".75"/>'
                 for wx in range(x + 8, x + w - 10, 14) for wy in range(430 - h, 404, 18) if rng.random() < .22]
        x += w + 3
    body += [
        _text(64, 130, "Kevin Daza", 82, weight=800),
        _text(66, 184, "Civil Engineer · AI Engineer · Full Stack", 27, WARM),
        _text(66, 232, "From load paths to neural networks.", 22, MUTED),
    ]
    return _document(1200, 420, "Kevin Daza, civil, AI and full stack engineer", "\n".join(body))


def _card(x, y, width, height, label, formulas, size=34):
    out = [f'<rect x="{x}" y="{y}" width="{width}" height="{height}" rx="14" fill="#0B1029" '
           f'fill-opacity=".72" stroke="{TOWER_EDGE}"/>', _text(x + 26, y + 36, label, 20, WARM, weight=600)]
    step = (height - 46) / len(formulas)
    out += [_text(x + width / 2, round(y + 46 + step * (i + .65)), f, size, FG, MATH, anchor="middle")
            for i, f in enumerate(formulas)]
    return "".join(out)


def equations() -> str:
    body = [
        _card(32, 32, 368, 180, "Structures", ["K·u = F", "EI·w'''' = q"]),
        _card(416, 32, 368, 180, "Numerical analysis", ["xₙ₊₁ = xₙ − f(xₙ)/f'(xₙ)"], 30),
        _card(800, 32, 368, 180, "Learning", ["θ ← θ − η∇ℒ"]),
        _card(32, 232, 1136, 156, "Where both worlds meet: physics-informed neural networks",
              ["ℒ = ℒ_data + λ‖EI·û'''' − q‖²"], 42),
    ]
    return _document(1200, 420, "Equations: K u = F, EI w'''' = q, Newton-Raphson, gradient descent "
                                "and the physics-informed loss", "\n".join(body))


def skyline(s: dict) -> str:
    ground, tallest = 370, max(s["weeks"]) or 1
    body = [_text(40, 48, "Commit skyline", 30, weight=700),
            _text(1160, 48, f'{s["total"]} contributions in the last year', 22, MUTED, anchor="end")]
    # Active weeks get wide towers; empty weeks share what is left as narrow lots.
    active = sum(1 for count in s["weeks"] if count)
    wide = min(48.0, 1134 / max(active, 1)) if active == 52 else min(48.0, (1134 - (52 - active) * 12) / max(active, 1))
    narrow = (1134 - active * wide) / max(52 - active, 1)
    centers, left = [], 33.0
    for count in s["weeks"]:
        slot = wide if count else narrow
        centers.append(left + (slot - 4) / 2)
        left += slot
    labelled = {}
    for week in sorted(range(len(s["weeks"])), key=lambda i: (-s["weeks"][i], -i)):
        if s["weeks"][week]:
            span = len(str(s["weeks"][week])) * 12
            if all(abs(centers[week] - centers[other]) >= (span + size) / 2 for other, size in labelled.items()):
                labelled[week] = span
    x = 33.0
    for week, count in enumerate(s["weeks"]):
        slot = wide if count else narrow
        width = round(slot - 4, 1)
        if not count:
            body.append(f'<g class="lot"><rect x="{x:.1f}" y="{ground - 6}" width="{width}" height="6" '
                        f'fill="{TOWER_EDGE}"/></g>')
            x += slot
            continue
        height = round(36 + 220 * count / tallest)
        top, middle = ground - height, x + width / 2
        columns = max(2, int((width - 3) // 9))
        margin = (width - columns * 9 + 4) / 2
        spots = [(x + margin + c * 9, y) for y in range(ground - 14, top + 4, -13) for c in range(columns)]
        windows = "".join(
            f'<rect{" class=" + chr(34) + "tw" + chr(34) if i < count else ""} style="animation-delay:{i % 7 * .7:.1f}s" '
            f'x="{wx:.1f}" y="{wy}" width="5" height="7" fill="{WARM if i < count else DARK_WINDOW}"/>'
            for i, (wx, wy) in enumerate(spots))
        body.append(
            f'<g class="building" data-commits="{count}">'
            f'<rect x="{x:.1f}" y="{top}" width="{width}" height="{height}" fill="{TOWER}" stroke="{TOWER_EDGE}"/>'
            f'<line x1="{middle:.1f}" y1="{top}" x2="{middle:.1f}" y2="{top - 14}" stroke="{MUTED}"/>'
            f'{windows}{_text(f"{middle:.1f}", top - 22, count, 20, WARM, anchor="middle") if week in labelled else ""}</g>')
        x += slot
    body += [f'<rect x="24" y="{ground}" width="1152" height="3" fill="{TOWER_EDGE}"/>',
             _text(34, 404, "52 weeks ago", 20, MUTED),
             _text(600, 404, "one building = one week · height = commits", 20, MUTED, anchor="middle"),
             _text(1166, 404, "this week", 20, MUTED, anchor="end")]
    return _document(1200, 420, f'Commit skyline: {s["total"]} contributions in the last 52 weeks',
                     "\n".join(body))


def languages(s: dict) -> str:
    body = [_text(30, 48, "Languages", 28, weight=700),
            _text(570, 48, "pᵢ = cᵢ / Σc", 24, MUTED, MATH, anchor="end")]
    total = sum(count for _, count in s["languages"])
    summary = []
    if not total:
        body.append(_text(300, 200, "no data yet", 26, MUTED, anchor="middle"))
    for i, (name, count) in enumerate(s["languages"] if total else []):
        y, share = 100 + i * 62, count / total
        summary.append(f"{name} {share:.0%}")
        body += [_edge((62, 193), (216, y), round(1.5 + share * 12, 1), .6), _node(216, y, delay=i * .6),
                 _text(242, y + 8, name), _text(570, y + 8, f"{share:.0%}", 22, WARM, anchor="end"),
                 f'<rect x="242" y="{y + 18}" width="{max(4, round(328 * share))}" height="6" rx="3" fill="{COOL}"/>']
    if total:
        body += [_node(62, 193, 11, WARM), _text(62, 232, "commits", 20, MUTED, anchor="middle")]
    body.append(_text(30, 340, "by each repository's main language", 20, MUTED))
    return _document(600, 360, "Languages by commits: " + (", ".join(summary) or "no data yet"), "\n".join(body))


def stats(s: dict) -> str:
    rows = [("Σ contributions", s["total"]), ("Longest streak", f'{s["longest_streak"]} days'),
            ("Weekly average μ", f'{s["weekly_mean"]:.2f}')]
    rows += [(label, value) for label, value in (
        ("Current streak", s["current_streak"]), ("Stars", s["stars"]),
        ("Pull requests", s["prs"]), ("Issues", s["issues"])) if value > 0]
    body = [_text(30, 48, "Results", 28, weight=700),
            _text(570, 48, "last 52 weeks", 20, MUTED, anchor="end")]
    step = min(72, 264 // len(rows))
    for i, (label, value) in enumerate(rows):
        y = 96 + i * step
        body += [_text(30, y, label, 22, MUTED), _text(570, y, value, 26, WARM, weight=700, anchor="end"),
                 f'<rect x="30" y="{y + 11}" width="540" height="1" fill="{TOWER_EDGE}"/>']
    return _document(600, 360, "Stats: " + ", ".join(f"{k} {v}" for k, v in rows), "\n".join(body))

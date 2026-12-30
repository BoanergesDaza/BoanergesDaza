"""Drawings that change with the data: the commit skyline and the results card."""
import math
import random
from xml.sax.saxutils import escape

BG, LINE, FG, MUTED = "#161b22", "#30363d", "#e6edf3", "#9aa4af"
STEEL, TOWER, GROUND, DARK = "#7d8fa6", "#2a3441", "#3a4553", "#171d26"
AMBER, CYAN = "#f2b84b", "#58c4dc"
ROWS_PER_TOWER = 14  # windows that fit in the tallest tower, per column


def _text(x, y, content, size=22, fill=FG, weight=400, anchor="start"):
    return (f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{weight}" text-anchor="{anchor}" '
            f'fill="{fill}">{escape(str(content))}</text>')


def _rect(x, y, width, height, fill, stroke="none", extra=""):
    return (f'<rect x="{x:.1f}" y="{y:.1f}" width="{width:.1f}" height="{height:.1f}" fill="{fill}" '
            f'stroke="{stroke}" {extra}/>')


def _line(x1, y1, x2, y2, color=STEEL, width=1.4):
    return (f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{color}" '
            f'stroke-width="{width}"/>')


def _document(height, title, body):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="600" height="{height}" viewBox="0 0 600 {height}" '
            f'font-family="-apple-system,Segoe UI,Helvetica,Arial,sans-serif" role="img">\n'
            f'<title>{escape(title)}</title>\n{_rect(.5, .5, 599, height - 1, BG, LINE, chr(114) + chr(120) + "=" + chr(34) + "12" + chr(34))}\n'
            + "\n".join(body) + "\n</svg>\n")


def _lot(x, ground, rng):
    parts = [_rect(x + 1, ground, 18, 6, GROUND)]
    kind = rng.randrange(3)
    if kind == 1:  # piles
        parts += [_rect(x + dx, ground + 6, 3, 11, GROUND) for dx in (3, 9, 14)]
    if kind == 2:  # rebar
        parts += [_line(x + dx, ground, x + dx, ground - 8, "#55647a", 1.5) for dx in (4, 9, 15)]
    return f'<g class="lot">{"".join(parts)}</g>'


def skyline(s: dict) -> str:
    weeks, starts = s["weeks"], s["week_starts"]
    # A narrow tower holds two columns; beyond that one window stands for several contributions.
    unit = max(1, math.ceil(max(weeks) / (2 * ROWS_PER_TOWER)))
    top_lit = math.ceil(max(weeks) / unit) or 1
    meaning = "one contribution" if unit == 1 else f"{unit} contributions"
    body = [_text(24, 40, "Commit skyline", 26, weight=700), _text(24, 70, f"One lit window = {meaning}", 22, MUTED)]
    for row, (ground, label) in enumerate(((295, "first 26 weeks"), (545, "last 26 weeks"))):
        labelled = []
        first = row * 26
        for k in sorted(range(first, first + 26), key=lambda i: (-weeks[i], -i)):
            span = len(str(weeks[k])) * 13
            if weeks[k] and all(abs(k - j) * 21.3 >= (span + size) / 2 for j, size in labelled):
                labelled.append((k, span))
        show = {k for k, _ in labelled}
        for i, k in enumerate(range(first, first + 26)):
            count, x = weeks[k], 24 + i * 21.3
            rng = random.Random(starts[k] or str(k))
            if not count:
                body.append(_lot(x, ground, rng))
                continue
            lit_count = math.ceil(count / unit)
            lonely = not (i and weeks[k - 1]) and not (i < 25 and weeks[k + 1])
            width = 34 if lonely else 20
            left = min(max(24, x + 10 - width / 2), 576 - width)
            columns = (width - 4) // 8
            rows = max(math.ceil(lit_count / columns), 3, round(ROWS_PER_TOWER * lit_count / top_lit))
            height = rows * 10 + 14
            top, middle = ground - height, left + width / 2
            parts = [_rect(left, top, width, height, TOWER, STEEL)]
            style = rng.randrange(3)
            if style == 0:
                parts += [_line(middle, top, middle, top - 14),
                          f'<circle cx="{middle:.1f}" cy="{top - 15}" r="3" fill="{CYAN}"/>']
            elif style == 1:
                parts.append(_rect(left + 4, top - 6, width - 8, 6, TOWER, STEEL))
            else:
                parts.append(f'<path d="M{left:.1f} {top}L{left + width:.1f} {top - 12}V{top}Z" '
                             f'fill="{TOWER}" stroke="{STEEL}"/>')
            margin = (width - columns * 8 + 3) / 2
            slots = [(c, r) for r in range(rows) for c in range(columns)]
            on = set(rng.sample(slots, lit_count))
            parts += [_rect(left + margin + c * 8, top + 7 + r * 10, 5, 6, AMBER if (c, r) in on else DARK,
                            extra='class="lit"' if (c, r) in on else "") for c, r in slots]
            if k in show:
                parts.append(_text(f"{middle:.1f}", top - 22, count, 22, AMBER, 700, "middle"))
            body.append(f'<g class="building" data-row="{row}">{"".join(parts)}</g>')
        body += [_line(22, ground, 578, ground), _text(24, ground + 40, label, 20, MUTED)]
    return _document(605, f'Commit skyline: {s["total"]} contributions in the last 52 weeks', body)


def results(s: dict) -> str:
    body = [_text(24, 40, "Languages", 26, weight=700), _text(576, 40, "share of commits", 20, MUTED, anchor="end")]
    total = sum(count for _, count in s["languages"])
    summary = []
    y = 82
    if not total:
        body.append(_text(300, 130, "no data yet", 24, MUTED, anchor="middle"))
        y = 180
    for name, count in s["languages"] if total else []:
        share = count / total
        summary.append(f"{name} {share:.0%}")
        short = name if len(name) <= 24 else name[:23] + "…"
        body += [_text(24, y, short), _text(576, y, f"{share:.0%}", 22, AMBER, 700, "end"),
                 _rect(24, y + 12, 552, 10, "#21262d", extra='rx="5"'),
                 _rect(24, y + 12, 552 * share, 10, CYAN, extra='rx="5"')]
        y += 56
    body.append(_line(24, y + 2, 576, y + 2, LINE, 1))
    days = lambda n: "day" if n == 1 else "days"
    cells = [(s["total"], "contributions"), (s["longest_streak"], f'best streak ({days(s["longest_streak"])})'),
             (f'{s["weekly_mean"]:.2f}', "per week")]
    cells += [(value, label) for value, label in (
        (s["current_streak"], "current streak"), (s["stars"], "stars"),
        (s["prs"], "pull requests"), (s["issues"], "issues")) if value > 0]
    for i, (value, label) in enumerate(cells):
        cx, cy = 110 + (i % 3) * 190, y + 54 + (i // 3) * 84
        body += [_text(cx, cy, value, 38, AMBER, 700, "middle"), _text(cx, cy + 34, label, 20, MUTED, anchor="middle")]
    height = y + 54 + ((len(cells) - 1) // 3) * 84 + 64
    facts = ", ".join(summary + [f"{value} {label}" for value, label in cells])
    return _document(height, "Languages and results: " + facts, body)

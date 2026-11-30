# -*- coding: utf-8 -*-
"""Render self-hosted profile visuals (stats, languages, changelog) as SVG."""
import math
from datetime import date

MONO = "ui-monospace, SFMono-Regular, Menlo, Consolas, 'JetBrains Mono', monospace"
MONTH_LABELS = ["JANV.", "FÉVR.", "MARS", "AVR.", "MAI", "JUIN",
                "JUIL.", "AOÛT", "SEPT.", "OCT.", "NOV.", "DÉC."]

PALETTES = {
    "dark": dict(
        bg1="#060F1C", bg2="#0B1B33", panel="#07111F", panel2="#0B1B33",
        bar="#0A1729", text="#F1F7FF", muted="#8FA6BF", dim="#7290A9",
        stroke="#1C3550", grid="#24425F", faint="#B5C6D9",
        cyan="#35DDF5", green="#46E6A5", blue="#3978FF", amber="#F5B83D",
        glow="#087EAA", donut=["#35DDF5", "#46E6A5", "#3978FF", "#F5B83D", "#A78BFA", "#64748B"],
    ),
    "light": dict(
        bg1="#F7FBFF", bg2="#E6F1FA", panel="#FFFFFF", panel2="#F4F9FE",
        bar="#ECF5FC", text="#0B1B33", muted="#4A6076", dim="#5F7589",
        stroke="#D2E2F0", grid="#DCE9F4", faint="#3D5468",
        cyan="#0891B2", green="#0E9F6E", blue="#2563EB", amber="#B45309",
        glow="#38BDF8", donut=["#0891B2", "#0E9F6E", "#2563EB", "#B45309", "#7C3AED", "#64748B"],
    ),
}

BRAND = ["cyan", "green", "blue", "amber"]


def esc(text):
    return (str(text).replace("&", "&amp;").replace("<", "&lt;")
            .replace(">", "&gt;").replace('"', "&quot;"))


def _shell(w, h, p, title, body):
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-labelledby="t">
  <title id="t">{esc(title)}</title>
  <defs>
    <linearGradient id="bg" x1="0" y1="0" x2="{w}" y2="{h}" gradientUnits="userSpaceOnUse">
      <stop stop-color="{p['bg1']}"/>
      <stop offset="1" stop-color="{p['bg2']}"/>
    </linearGradient>
  </defs>
  <rect width="{w}" height="{h}" rx="22" fill="url(#bg)"/>
  <rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="21" fill="none" stroke="{p['stroke']}"/>
{body}
</svg>
'''


def render_stats(stats, theme="dark"):
    p = PALETTES[theme]
    values = [
        (stats["repos"], "DÉPÔTS PUBLICS"),
        (stats["commits"], "COMMITS PUBLICS"),
        (stats["stars"], "ÉTOILES"),
        (stats["followers"], "FOLLOWERS"),
    ]
    cells = []
    for i, (value, label) in enumerate(values):
        cx = 150 + i * 300
        color = p[BRAND[i % 4]]
        cells.append(
            f'  <text x="{cx}" y="94" text-anchor="middle" fill="{color}" font-family="{MONO}" '
            f'font-size="46" font-weight="800" letter-spacing="1">{esc(value)}</text>\n'
            f'  <rect x="{cx - 14}" y="108" width="28" height="3" rx="1.5" fill="{color}" opacity=".85"/>\n'
            f'  <text x="{cx}" y="136" text-anchor="middle" fill="{p["dim"]}" font-family="{MONO}" '
            f'font-size="10" letter-spacing="1.8">{label}</text>'
        )
    seps = "".join(
        f'  <path d="M{300 * i} 46V144" stroke="{p["stroke"]}" stroke-opacity=".8"/>'
        for i in range(1, 4)
    )
    body = (
        f'  <text x="1160" y="30" text-anchor="end" fill="{p["dim"]}" font-family="{MONO}" '
        f'font-size="9" letter-spacing="1.6">AUTO · MAJ {stats["updated"]}</text>\n'
        + seps + "\n" + "\n".join(cells)
    )
    return _shell(1200, 176, p, "Statistiques GitHub auto-générées", body)


def render_languages(langs, theme="dark"):
    p = PALETTES[theme]
    top = langs[:5]
    rest = round(100 - sum(v for _, v in top), 1)
    entries = top + ([("Autres", rest)] if rest > 0 else [])

    r = 88
    c = 2 * math.pi * r
    segments, offset = [], 0.0
    for i, (_, pct) in enumerate(entries):
        length = max(c * pct / 100 - 2.5, 0.8)
        segments.append(
            f'    <circle cx="170" cy="176" r="{r}" fill="none" stroke="{p["donut"][i]}" stroke-width="26" '
            f'stroke-linecap="round" stroke-dasharray="{length:.2f} {c - length:.2f}" '
            f'stroke-dashoffset="{-offset * c / 100:.2f}" transform="rotate(-90 170 176)"/>'
        )
        offset += pct

    legend = []
    y = 86
    for i, (name, pct) in enumerate(entries):
        bar = max(300 * pct / 40.0, 4)
        legend.append(
            f'  <circle cx="432" cy="{y - 4}" r="4" fill="{p["donut"][i]}"/>\n'
            f'  <text x="448" y="{y}" fill="{p["text"]}" font-family="{MONO}" font-size="11.5">{esc(name)}</text>\n'
            f'  <text x="880" y="{y}" text-anchor="end" fill="{p["faint"]}" font-family="{MONO}" '
            f'font-size="11" font-weight="700">{("%.1f" % pct).replace(".", ",")} %</text>\n'
            f'  <rect x="448" y="{y + 9}" width="432" height="4" rx="2" fill="{p["stroke"]}" opacity=".55"/>\n'
            f'  <rect x="448" y="{y + 9}" width="{bar:.1f}" height="4" rx="2" fill="{p["donut"][i]}" opacity=".9"/>'
        )
        y += 33

    body = (
        f'  <text x="40" y="40" fill="{p["dim"]}" font-family="{MONO}" font-size="9.5" letter-spacing="2">'
        f'LANGAGES // PART DU CODE PUBLIC</text>\n'
        f'  <circle cx="170" cy="176" r="60" fill="none" stroke="{p["stroke"]}" stroke-width="1"/>\n'
        + "\n".join(segments) + f'''
  <text x="170" y="168" text-anchor="middle" fill="{p["dim"]}" font-family="{MONO}" font-size="8.5" letter-spacing="1.4">{esc(entries[0][0]).upper()}</text>
  <text x="170" y="196" text-anchor="middle" fill="{p["cyan"]}" font-family="{MONO}" font-size="24" font-weight="800">{("%.1f" % entries[0][1]).replace(".", ",")} %</text>
''' + "\n".join(legend)
    )
    return _shell(920, 320, p, "Répartition des langages du code public", body)


def render_activity(days, total, theme="dark"):
    p = PALETTES[theme]
    lead = date.fromisoformat(days[0]["date"]).weekday()
    flat = [None] * lead + days
    weeks = [flat[i:i + 7] for i in range(0, len(flat), 7)][:53]

    x0, y0, pitch, size = 70, 62, 17, 13

    def fill_for(count):
        if not count:
            return p["bar"], ".9"
        if count <= 2:
            return p["cyan"], ".25"
        if count <= 5:
            return p["cyan"], ".48"
        if count <= 9:
            return p["cyan"], ".72"
        return p["green"], "1"

    cells, months, prev_month = [], [], None
    for wi, week in enumerate(weeks):
        first = next((d for d in week if d), None)
        if first:
            month = first["date"][:7]
            if prev_month and month != prev_month and wi - months[-1][1] >= 2:
                months.append((MONTH_LABELS[int(month[5:7]) - 1], wi))
            elif prev_month is None:
                months.append((MONTH_LABELS[int(month[5:7]) - 1], wi))
            prev_month = month
        for di, day in enumerate(week):
            if not day:
                continue
            color, op = fill_for(day["contributionCount"])
            cells.append(
                f'  <rect x="{x0 + wi * pitch}" y="{y0 + di * pitch}" width="{size}" height="{size}" rx="3" '
                f'fill="{color}" fill-opacity="{op}" stroke="{p["stroke"]}" stroke-opacity=".35" stroke-width=".6"/>'
            )

    month_labels = "".join(
        f'  <text x="{x0 + wi * pitch}" y="50" fill="{p["dim"]}" font-family="{MONO}" font-size="8.5" '
        f'letter-spacing="1">{name}</text>' for name, wi in months if wi <= 49
    )
    weekdays = "".join(
        f'  <text x="60" y="{y0 + di * pitch + 10}" text-anchor="end" fill="{p["dim"]}" font-family="{MONO}" '
        f'font-size="8" letter-spacing=".6">{label}</text>'
        for di, label in ((0, "LUN"), (2, "MER"), (4, "VEN"))
    )

    legend_y = 196
    legend = []
    for i, op in enumerate([".18", ".38", ".62", ".86", "1"]):
        color = p["green"] if i == 4 else p["cyan"]
        legend.append(
            f'  <rect x="{770 + i * 16}" y="{legend_y}" width="11" height="11" rx="2.5" fill="{color}" '
            f'fill-opacity="{op}" stroke="{p["stroke"]}" stroke-opacity=".35" stroke-width=".6"/>'
        )
    body = (
        f'  <text x="34" y="34" fill="{p["dim"]}" font-family="{MONO}" font-size="9" '
        f'letter-spacing="1.8">CARTE DE CONTRIBUTIONS // 12 DERNIERS MOIS</text>\n'
        f'  <text x="966" y="34" text-anchor="end" fill="{p["dim"]}" font-family="{MONO}" font-size="9" '
        f'letter-spacing="1.4">{esc(total)} CONTRIBUTIONS</text>\n'
        + month_labels + "\n" + weekdays + "\n" + "\n".join(cells) + "\n"
        f'  <text x="742" y="{legend_y + 9}" text-anchor="end" fill="{p["dim"]}" font-family="{MONO}" '
        f'font-size="8" letter-spacing="1.2">MOINS</text>\n'
        + "\n".join(legend) + "\n"
        f'  <text x="866" y="{legend_y + 9}" fill="{p["dim"]}" font-family="{MONO}" font-size="8" '
        f'letter-spacing="1.2">PLUS</text>'
    )
    return _shell(1000, 240, p, "Carte de contributions sur 12 mois", body)


def render_streak(s, theme="dark"):
    p = PALETTES[theme]
    cells_data = [
        (s["current"], "SÉRIE ACTUELLE", s["current_range"], "cyan"),
        (s["best"], "MEILLEURE SÉRIE", s["best_range"], "green"),
        (s["active_days"], "JOURS ACTIFS", "SUR 365 JOURS", "blue"),
    ]
    cells = []
    for i, (value, label, sub, key) in enumerate(cells_data):
        cx = 180 + i * 280
        cells.append(
            f'  <text x="{cx}" y="104" text-anchor="middle" fill="{p[key]}" font-family="{MONO}" '
            f'font-size="42" font-weight="800">{esc(value)}</text>\n'
            f'  <rect x="{cx - 14}" y="116" width="28" height="3" rx="1.5" fill="{p[key]}" opacity=".85"/>\n'
            f'  <text x="{cx}" y="140" text-anchor="middle" fill="{p["dim"]}" font-family="{MONO}" '
            f'font-size="9.5" letter-spacing="1.6">{label}</text>\n'
            f'  <text x="{cx}" y="158" text-anchor="middle" fill="{p["muted"]}" font-family="{MONO}" '
            f'font-size="9" letter-spacing=".8">{esc(sub)}</text>'
        )
    seps = "".join(
        f'  <path d="M{320 + i * 280} 40V168" stroke="{p["stroke"]}" stroke-opacity=".8"/>'
        for i in range(2)
    )
    body = (
        f'  <text x="34" y="34" fill="{p["dim"]}" font-family="{MONO}" font-size="9" '
        f'letter-spacing="1.8">SÉRIE DE CONTRIBUTIONS // 12 DERNIERS MOIS</text>\n'
        f'  <text x="886" y="34" text-anchor="end" fill="{p["dim"]}" font-family="{MONO}" font-size="9" '
        f'letter-spacing="1.4">{esc(s["total"])} CONTRIBUTIONS</text>\n'
        + seps + "\n" + "\n".join(cells)
    )
    return _shell(920, 196, p, "Série de contributions", body)


def render_changelog(items, theme="dark"):
    p = PALETTES[theme]
    rows = []
    y = 86
    for i, item in enumerate(items[:5]):
        desc = item["desc"]
        if len(desc) > 74:
            desc = desc[:73] + "…"
        rows.append(
            f'  <text x="42" y="{y}" fill="{p["dim"]}" font-family="{MONO}" font-size="9.5" letter-spacing=".8">{esc(item["date"])}</text>\n'
            f'  <text x="176" y="{y}" fill="{p["text"]}" font-family="{MONO}" font-size="12.5" font-weight="700">{esc(item["name"])}</text>\n'
            f'  <text x="176" y="{y + 17}" fill="{p["muted"]}" font-family="{MONO}" font-size="10" letter-spacing=".3">{esc(desc)}</text>\n'
            f'  <path d="M1120 {y - 4}l6 6-6 6" stroke="{p[BRAND[i % 4]]}" stroke-width="1.8" fill="none" stroke-linecap="round" stroke-linejoin="round" opacity=".8"/>'
        )
        if i < len(items[:5]) - 1:
            rows.append(f'  <path d="M42 {y + 27}H1158" stroke="{p["stroke"]}" stroke-opacity=".6"/>')
        y += 44

    body = (
        f'  <text x="42" y="42" fill="{p["dim"]}" font-family="{MONO}" font-size="9.5" letter-spacing="2">'
        f'DERNIÈRES LIVRAISONS</text>\n'
        f'  <text x="1158" y="42" text-anchor="end" fill="{p["dim"]}" font-family="{MONO}" font-size="9" '
        f'letter-spacing="1.4">AUTO · TOUTES LES 6 H</text>\n'
        + "\n".join(rows)
    )
    return _shell(1200, 286, p, "Derniers dépôts mis à jour", body)


def _mix(hexc, target, t):
    a = [int(hexc[i:i + 2], 16) for i in (1, 3, 5)]
    b = [int(target[i:i + 2], 16) for i in (1, 3, 5)]
    return "#%02x%02x%02x" % tuple(round(a[i] + (b[i] - a[i]) * t) for i in range(3))


def render_topology(theme="dark"):
    p = PALETTES[theme]
    s = 34
    ox, oy = 600, 372
    cos30 = 0.8660254

    def P(x, y, z):
        return (ox + (x - y) * cos30 * s, oy + (x + y) * 0.5 * s - z * s)

    def poly(pts, fill, extra=""):
        d = " ".join(f"{a:.1f},{b:.1f}" for a, b in pts)
        return f'  <polygon points="{d}" fill="{fill}"{extra}/>'

    def face(pts, fill, opacity=1.0):
        return poly(pts, fill, f' stroke="{p["bg1"]}" stroke-opacity=".35" stroke-width=".8" fill-opacity="{opacity}"')

    def box(x, y, w, d, h, color, z0=0.0, opacity=1.0):
        hw, hd = w / 2, d / 2
        top = [P(x - hw, y - hd, z0 + h), P(x + hw, y - hd, z0 + h),
               P(x + hw, y + hd, z0 + h), P(x - hw, y + hd, z0 + h)]
        right = [P(x + hw, y - hd, z0 + h), P(x + hw, y + hd, z0 + h),
                 P(x + hw, y + hd, z0), P(x + hw, y - hd, z0)]
        front = [P(x - hw, y + hd, z0 + h), P(x + hw, y + hd, z0 + h),
                 P(x + hw, y + hd, z0), P(x - hw, y + hd, z0)]
        return "\n".join([
            face(front, _mix(color, "#000000", 0.24 if theme == "light" else 0.32), opacity),
            face(right, _mix(color, "#000000", 0.10 if theme == "light" else 0.16), opacity),
            face(top, _mix(color, "#FFFFFF", 0.30), opacity),
        ])

    def rhombus(x, y, w, d, z, fill, opacity):
        pts = [P(x - w / 2, y - d / 2, z), P(x + w / 2, y - d / 2, z),
               P(x + w / 2, y + d / 2, z), P(x - w / 2, y + d / 2, z)]
        return poly(pts, fill, f' fill-opacity="{opacity}" stroke="{fill}" stroke-opacity=".45" stroke-width=".8"')

    def plate_faces():
        w, d, h, z0 = 12, 9, 0.35, -0.35
        hw, hd = w / 2, d / 2
        top = [P(-hw, -hd, 0), P(hw, -hd, 0), P(hw, hd, 0), P(-hw, hd, 0)]
        right = [P(hw, -hd, 0), P(hw, hd, 0), P(hw, hd, z0), P(hw, -hd, z0)]
        front = [P(-hw, hd, 0), P(hw, hd, 0), P(hw, hd, z0), P(-hw, hd, z0)]
        if theme == "dark":
            c_top, c_right, c_front = "#0A1830", "#071323", "#050D18"
        else:
            c_top, c_right, c_front = "#FFFFFF", "#E9F3FB", "#D9E9F6"
        return "\n".join([
            poly(front, c_front, f' stroke="{p["bg1"]}" stroke-opacity=".4" stroke-width=".8"'),
            poly(right, c_right, f' stroke="{p["bg1"]}" stroke-opacity=".4" stroke-width=".8"'),
            poly(top, c_top, f' stroke="{p["stroke"]}" stroke-opacity=".7" stroke-width="1"'),
        ])

    pillars = [(i, -4.6 + i * 2.3, 1.05 + i * 0.42, p[BRAND[i % 4]])
               for i in range(5)]
    names = ["SENSING", "SUPERVISION", "API", "INTERFACE", "DELIVERY"]

    grid = []
    for gx in range(-6, 7):
        a, b = P(gx, -4.5, 0.02), P(gx, 4.5, 0.02)
        grid.append(f'  <path d="M{a[0]:.1f} {a[1]:.1f}L{b[0]:.1f} {b[1]:.1f}" stroke="{p["cyan"]}" stroke-opacity=".13" stroke-width=".6"/>')
    for gy in range(-4, 5):
        a, b = P(-6, gy, 0.02), P(6, gy, 0.02)
        grid.append(f'  <path d="M{a[0]:.1f} {a[1]:.1f}L{b[0]:.1f} {b[1]:.1f}" stroke="{p["cyan"]}" stroke-opacity=".13" stroke-width=".6"/>')

    tops = [P(x, 0.6, h) for _, x, h, _ in pillars]
    link_path = "M" + "L".join(f"{a:.1f} {b:.1f}" for a, b in tops)
    links = (
        f'  <path d="{link_path}" fill="none" stroke="{p["cyan"]}" stroke-opacity=".45" stroke-width="1.4"/>\n'
        f'  <path d="{link_path}" fill="none" stroke="{p["cyan"]}" stroke-width="1.5" stroke-dasharray="7 9">\n'
        f'    <animate attributeName="stroke-dashoffset" from="0" to="-64" dur="1.8s" repeatCount="indefinite"/>\n'
        f'  </path>'
    )

    packets = []
    for i, delay in enumerate((0, 2.0, 4.0)):
        packets.append(
            f'  <g opacity=".95">\n'
            f'    <animateMotion dur="6s" begin="{delay}s" repeatCount="indefinite" path="{link_path}"/>\n'
            f'    <circle r="7" fill="{p["green"]}" fill-opacity=".16"/>\n'
            f'    <circle r="3" fill="{p["green"]}"/>\n'
            f'  </g>'
        )

    labels = []
    for i, x, h, color in pillars:
        px, py = P(x, 1.35, 0)
        labels.append(
            f'  <text x="{px:.1f}" y="{py + 16:.1f}" text-anchor="middle" fill="{color}" '
            f'font-family="{MONO}" font-size="9" font-weight="700" letter-spacing=".6">{i + 1:02d}</text>\n'
            f'  <text x="{px:.1f}" y="{py + 29:.1f}" text-anchor="middle" fill="{p["faint"]}" '
            f'font-family="{MONO}" font-size="7.6" letter-spacing=".7">{names[i]}</text>'
        )

    cx, cy = 0.2, 0.5
    cloud_anchor = P(cx, cy, 4.05)
    beams = (
        f'  <path d="M{cloud_anchor[0]:.1f} {cloud_anchor[1]:.1f}L{tops[2][0]:.1f} {tops[2][1]:.1f}" '
        f'fill="none" stroke="{p["cyan"]}" stroke-opacity=".5" stroke-width="1.2" stroke-dasharray="4 7">\n'
        f'    <animate attributeName="stroke-dashoffset" from="0" to="-44" dur="2.4s" repeatCount="indefinite"/>\n'
        f'  </path>\n'
        f'  <path d="M{cloud_anchor[0]:.1f} {cloud_anchor[1]:.1f}L{tops[4][0]:.1f} {tops[4][1]:.1f}" '
        f'fill="none" stroke="{p["green"]}" stroke-opacity=".38" stroke-width="1.2" stroke-dasharray="4 7">\n'
        f'    <animate attributeName="stroke-dashoffset" from="0" to="-44" dur="2.9s" repeatCount="indefinite"/>\n'
        f'  </path>'
    )
    cloud_color = p["blue"] if theme == "light" else p["cyan"]
    cloud = (
        f'  <g>\n'
        f'    <animateTransform attributeName="transform" type="translate" values="0 0; 0 -7; 0 0" '
        f'dur="8s" repeatCount="indefinite" calcMode="spline" keyTimes="0;.5;1" keySplines=".45 0 .55 1;.45 0 .55 1"/>\n'
        + rhombus(cx, cy, 5.0, 3.2, 4.10, cloud_color, ".06") + "\n"
        + rhombus(cx, cy, 4.2, 2.7, 4.42, cloud_color, ".10") + "\n"
        + rhombus(cx, cy, 3.4, 2.2, 4.72, cloud_color, ".18") + "\n"
        + rhombus(cx, cy, 2.4, 1.6, 5.00, cloud_color, ".30") + "\n"
        f'  </g>'
    )

    particles = []
    for i, (px, py, dur) in enumerate([(180, 470, 5), (300, 505, 6.5), (880, 460, 5.8),
                                       (1010, 500, 7.2), (700, 520, 6.2), (420, 440, 7.8)]):
        particles.append(
            f'  <circle cx="{px}" cy="{py}" r="{1.6 + (i % 3) * .5}" fill="{p["cyan"]}" opacity=".2">\n'
            f'    <animate attributeName="opacity" values=".08;.45;.08" dur="{dur}s" repeatCount="indefinite"/>\n'
            f'  </circle>'
        )

    body = (
        f'  <defs>\n'
        f'    <radialGradient id="tglow" cx="0" cy="0" r="1" gradientTransform="translate(600 398) scale(400 96)" gradientUnits="userSpaceOnUse">\n'
        f'      <stop stop-color="{p["cyan"]}" stop-opacity=".22"/>\n'
        f'      <stop offset="1" stop-color="{p["cyan"]}" stop-opacity="0"/>\n'
        f'    </radialGradient>\n'
        f'  </defs>\n'
        f'  <ellipse cx="600" cy="398" rx="400" ry="96" fill="url(#tglow)"/>\n'
        f'  <text x="34" y="34" fill="{p["dim"]}" font-family="{MONO}" font-size="9" letter-spacing="1.8">'
        f'TOPOLOGIE // VUE ISOMÉTRIQUE</text>\n'
        f'  <text x="1166" y="34" text-anchor="end" fill="{p["dim"]}" font-family="{MONO}" font-size="9" '
        f'letter-spacing="1.4">05 ÉTAGES · 01 CLOUD</text>\n'
        + "\n".join(particles) + "\n"
        + plate_faces() + "\n"
        + "\n".join(grid) + "\n"
        + beams + "\n"
        + "\n".join(box(x, 0.6, 1.1, 1.1, h, color) for _, x, h, color in pillars) + "\n"
        + links + "\n" + cloud + "\n"
        + f'  <text x="748" y="208" fill="{p["muted"]}" '
        f'font-family="{MONO}" font-size="8.5" letter-spacing="2">CLOUD · IA</text>\n'
        + "\n".join(labels) + "\n"
        + "\n".join(packets)
    )
    return _shell(1200, 560, p, "Topologie du système en isométrie 3D", body)

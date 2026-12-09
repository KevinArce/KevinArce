#!/usr/bin/env python3
"""Builds assets/bloch-cat.svg, the animated hero image of the profile README.

A qubit state vector spirals from |0> ("works") to |1> ("fails") and back on a Bloch
sphere, while an orange cat follows it with its eyes like a laser pointer.

GitHub shows README SVGs as sandboxed images: no scripts, no external resources. So the
state vector is animated with SMIL, driven by tables of samples computed here, and the
cat's tail, blink and ear use CSS keyframes. All colours live in the <style> palette.

Usage:  python3 scripts/build_hero.py               writes assets/bloch-cat.svg for the README: a wide
                                                    banner that follows the reader's light or dark setting
        python3 scripts/build_hero.py --site PATH   writes the same animation for arcelabs.com: always
                                                    dark, with the equation stacked under the sphere
                                                    (PATH is public/bloch-cat.svg in ArceLabs-Landing)
Tests:  python3 -m unittest discover -s scripts
"""
import math
import sys
from pathlib import Path

OUT = Path(__file__).resolve().parent.parent / "assets" / "bloch-cat.svg"

WIDTH, HEIGHT = 720, 270            # the wide layout
CX, CY, R = 300, 135, 95           # sphere centre and radius, px
ELEVATION = math.radians(18)        # camera tilt above the equator
AZIMUTH = math.radians(-25)         # turn about z, so the x axis points down-left
WINDINGS = 4                        # turns about z on the way from |0> to |1>
SAMPLES = 240                       # animation keyframes per loop
DURATION = "16s"
TRAIL = 0.07                        # comet tail, as a fraction of the orbit length

CAT_X, CAT_Y, CAT_SCALE = 114, 138, 1.3   # origin (between the shoulders) and size of the cat
EYE_Y = -22                         # eye height in the cat's own units
EYE_RX, EYE_RY, PUPIL_RX, PUPIL_RY = 7, 7.5, 2.8, 5.2
BAR_X, BAR_Y, BAR_WIDTH, BAR_HEIGHT = 452, 153, 240, 12
STATIC_STATE = (math.pi / 2, math.radians(100))  # shown when motion is reduced: 50/50
READOUT_TOP = 64                    # top of the equation and bottom of the caption under the
READOUT_BOTTOM = BAR_Y + 50         # bar, in the wide layout

# Canvas size per layout, and how far the readout (equation and bar) moves from its place in
# the wide layout. "wide" is the README banner: cat, sphere and readout side by side.
# "stacked" centres the readout under the sphere, for the hero column on arcelabs.com.
SIZES = {"wide": (WIDTH, HEIGHT), "stacked": (420, 440)}
READOUT_OFFSET = {"wide": (0, 0), "stacked": ((420 - BAR_WIDTH) // 2 - BAR_X, 222)}


def trajectory(samples=SAMPLES):
    """(theta, phi) at evenly spaced times over one loop: |0> -> |1> -> |0>."""
    points = []
    for i in range(samples + 1):
        t = i / samples
        theta = math.pi * (1 - math.cos(2 * math.pi * t)) / 2
        phi = 2 * math.pi * WINDINGS * t
        points.append((theta, phi))
    return points


def project(theta, phi):
    """Orthographic projection of the Bloch vector at (theta, phi).

    Returns (x, y, depth): x and y are px offsets from the sphere centre (SVG y grows
    downwards), depth is in [-1, 1] and positive towards the viewer.
    """
    x = math.sin(theta) * math.cos(phi)
    y = math.sin(theta) * math.sin(phi)
    z = math.cos(theta)
    toward = x * math.cos(AZIMUTH) - y * math.sin(AZIMUTH)
    right = x * math.sin(AZIMUTH) + y * math.cos(AZIMUTH)
    screen_x = R * right
    screen_y = R * (toward * math.sin(ELEVATION) - z * math.cos(ELEVATION))
    depth = toward * math.cos(ELEVATION) + z * math.sin(ELEVATION)
    return screen_x, screen_y, depth


def p_works(theta):
    """Born rule: probability of measuring |0> ("works") at polar angle theta."""
    return math.cos(theta / 2) ** 2


def num(value):
    """Shortest one-decimal form of a number: 12.0 -> '12', -0.04 -> '0'."""
    text = ("%.1f" % value).rstrip("0").rstrip(".")
    return "0" if text in ("-0", "") else text


def pupil_offset(x, y):
    """How far the cat's pupils shift to look at the point (x, y), in the cat's units."""
    eye_x, eye_y = CAT_X, CAT_Y + EYE_Y * CAT_SCALE
    distance = math.hypot(x - eye_x, y - eye_y)
    vertical = max(-1.0, min(1.0, (y - eye_y) / distance / 0.45))
    horizontal = (x - (CX - R)) / (2 * R)
    return 1.6 + 1.6 * horizontal, 2.2 * vertical


def depth_opacity(depth):
    """Dim the state vector while it is on the far side of the sphere."""
    return 0.45 + 0.55 * max(0.0, min(1.0, (depth + 0.3) / 0.6))


def animate(attribute, values, kind=None):
    tag = "animateTransform" if kind else "animate"
    kind_attribute = ' type="%s"' % kind if kind else ""
    return '<%s attributeName="%s"%s dur="%s" repeatCount="indefinite" values="%s"/>' % (
        tag, attribute, kind_attribute, DURATION, ";".join(values))


PALETTE = {
    "blue": "#2563EB", "red": "#DC2626", "ink": "#6E7781",
    "fur": "#F97316", "fur-dark": "#C2410C", "cream": "#FFEDD5", "pink": "#FDA4AF", "pupil": "#1F2937",
}
DARK = {"blue": "#3B82F6", "red": "#EF4444", "ink": "#8B949E"}   # replaces those on a dark page


def palette_css(scheme):
    """The colour variables: "auto" follows the reader's setting, "dark" is always dark."""
    def root(colours):
        return ":root{%s}" % ";".join("--%s:%s" % item for item in colours.items())
    if scheme == "auto":
        return "%s\n@media (prefers-color-scheme:dark){%s}\n" % (root(PALETTE), root(DARK))
    if scheme == "dark":
        return root({**PALETTE, **DARK}) + "\n"
    raise ValueError("unknown scheme %r: use 'auto' or 'dark'" % scheme)


STYLE = """\
text{font:700 20px ui-monospace,SFMono-Regular,"SF Mono",Menlo,Consolas,"DejaVu Sans Mono",monospace}
.ket{font-size:17px}.small{font-size:12px}
.f-blue{fill:var(--blue)}.f-red{fill:var(--red)}.f-ink{fill:var(--ink)}.f-fur{fill:var(--fur)}.f-dark{fill:var(--fur-dark)}
.f-cream{fill:var(--cream)}.f-pink{fill:var(--pink)}.f-pupil{fill:var(--pupil)}.f-state{fill:url(#state)}.f-glass{fill:url(#glass)}
.s-ink{stroke:var(--ink)}.s-fur{stroke:var(--fur)}.s-dark{stroke:var(--fur-dark)}.s-state{stroke:url(#state)}
.stop-blue{stop-color:var(--blue)}.stop-red{stop-color:var(--red)}
.tail,.lid,.ear{transform-box:fill-box}
.tail{transform-origin:100% 100%;animation:swish 3.2s ease-in-out infinite alternate}
.lid{transform-origin:50% 50%;transform:scaleY(0);animation:blink 5.6s infinite}
.ear{transform-origin:50% 100%;animation:twitch 7.3s infinite}
@keyframes swish{from{transform:rotate(-8deg)}to{transform:rotate(10deg)}}
@keyframes blink{0%,91%,100%{transform:scaleY(0)}95%{transform:scaleY(1)}}
@keyframes twitch{0%,86%,100%{transform:rotate(0)}90%{transform:rotate(12deg)}95%{transform:rotate(-4deg)}}
.static{display:none}
@media (prefers-reduced-motion:reduce){.moving{display:none}.static{display:inline}.tail,.lid,.ear{animation:none}}
"""


def sphere():
    equator_ry = num(R * math.sin(ELEVATION))
    left, right = CX - R, CX + R
    north_x, north_y, _ = project(0, 0)
    south_x, south_y, _ = project(math.pi, 0)
    x_axis = project(math.pi / 2, 0)
    y_axis = project(math.pi / 2, math.pi / 2)
    parts = [
        '<circle cx="%d" cy="%d" r="%d" class="f-glass s-ink" stroke-width="1.5"/>' % (CX, CY, R),
        # Equator: the far half (upper arc) dashed, the near half (lower arc) solid.
        '<path d="M%d,%d A%d,%s 0 0 1 %d,%d" class="s-ink" fill="none" stroke-width="1" stroke-dasharray="3 5"/>'
        % (left, CY, R, equator_ry, right, CY),
        '<path d="M%d,%d A%d,%s 0 0 0 %d,%d" class="s-ink" fill="none" stroke-width="1.2"/>'
        % (left, CY, R, equator_ry, right, CY),
        '<line x1="%s" y1="%s" x2="%s" y2="%s" class="s-ink" stroke-width="1" stroke-dasharray="3 5"/>'
        % (num(CX + north_x), num(CY + north_y), num(CX + south_x), num(CY + south_y)),
    ]
    for label, (axis_x, axis_y, _) in (("x", x_axis), ("y", y_axis)):
        parts.append(
            '<line x1="%d" y1="%d" x2="%s" y2="%s" class="s-ink" stroke-width="1" stroke-dasharray="3 5"/>'
            % (CX, CY, num(CX + axis_x), num(CY + axis_y)))
        parts.append(
            '<text x="%s" y="%s" class="small f-ink" text-anchor="middle">%s</text>'
            % (num(CX + axis_x * 1.15), num(CY + axis_y * 1.15 + 4), label))
    parts += [
        '<circle cx="%s" cy="%s" r="3.5" class="f-blue"/>' % (num(CX + north_x), num(CY + north_y)),
        '<circle cx="%s" cy="%s" r="3.5" class="f-red"/>' % (num(CX + south_x), num(CY + south_y)),
        '<text x="%d" y="%d" class="ket f-blue" text-anchor="middle">|0⟩</text>' % (CX, CY - R - 12),
        '<text x="%d" y="%d" class="ket f-red" text-anchor="middle">|1⟩</text>' % (CX, CY + R + 26),
        '<circle cx="%d" cy="%d" r="2.5" class="f-ink"/>' % (CX, CY),
    ]
    return "\n".join(parts)


def state_vector(xs, ys, depths, offsets):
    """The orbit, its comet tail, and the vector with its tip: animated and static."""
    orbit = "M" + " L".join("%s,%s" % (num(x), num(y)) for x, y in zip(xs, ys)) + " Z"
    static_x, static_y, _ = project(*STATIC_STATE)
    static_x, static_y = num(CX + static_x), num(CY + static_y)
    vector = '<path d="M%d,%d L%s,%s" class="s-state" fill="none" stroke-width="3" stroke-linecap="round">%s</path>'
    tip = '<circle cx="%s" cy="%s" r="5.5" class="f-state s-state" stroke-width="9" stroke-opacity=".3">%s</circle>'
    return "\n".join([
        '<path d="%s" class="s-state" fill="none" stroke-width="1.2" opacity=".5"/>' % orbit,
        '<g class="moving">',
        '<path d="%s" pathLength="1" class="s-state" fill="none" stroke-width="3.5" stroke-linecap="round" '
        'stroke-dasharray="%s %s">%s</path>'
        % (orbit, TRAIL, 1 - TRAIL, animate("stroke-dashoffset", ["%.4f" % (TRAIL - o) for o in offsets])),
        "<g>" + animate("opacity", ["%.2f" % depth_opacity(d) for d in depths]),
        vector % (CX, CY, num(xs[0]), num(ys[0]), animate(
            "d", ["M%d,%d L%s,%s" % (CX, CY, num(x), num(y)) for x, y in zip(xs, ys)])),
        tip % (num(xs[0]), num(ys[0]),
               animate("cx", [num(x) for x in xs]) + animate("cy", [num(y) for y in ys])),
        "</g>",
        "</g>",
        '<g class="static">',
        vector % (CX, CY, static_x, static_y, ""),
        tip % (static_x, static_y, ""),
        "</g>",
    ])


def readout(thetas, offset):
    """The equation and the P(works) / P(fails) bar, moved by `offset` from the wide layout."""
    bar = '<rect x="%d" y="%d" width="%s" height="%d" rx="%d" class="f-blue">%s</rect>'
    radius = BAR_HEIGHT // 2
    return "\n".join([
        '<g transform="translate(%d %d)">' % offset,
        '<text x="%d" y="%d" class="f-ink">|code⟩ =</text>' % (BAR_X, READOUT_TOP + 20),
        '<text x="%d" y="%d"><tspan class="f-ink">α</tspan><tspan class="f-blue">|works⟩</tspan>'
        '<tspan class="f-ink"> + β</tspan><tspan class="f-red">|fails⟩</tspan></text>' % (BAR_X, READOUT_TOP + 48),
        '<text x="%d" y="%d" class="small f-blue">P(works)</text>' % (BAR_X, BAR_Y - 7),
        '<text x="%d" y="%d" class="small f-red" text-anchor="end">P(fails)</text>' % (BAR_X + BAR_WIDTH, BAR_Y - 7),
        '<rect x="%d" y="%d" width="%d" height="%d" rx="%d" class="f-red"/>'
        % (BAR_X, BAR_Y, BAR_WIDTH, BAR_HEIGHT, radius),
        '<g class="moving">',
        bar % (BAR_X, BAR_Y, BAR_WIDTH, BAR_HEIGHT, radius,
               animate("width", [num(BAR_WIDTH * p_works(t)) for t in thetas])),
        "</g>",
        '<g class="static">',
        bar % (BAR_X, BAR_Y, num(BAR_WIDTH * p_works(STATIC_STATE[0])), BAR_HEIGHT, radius, ""),
        "</g>",
        '<text x="%d" y="%d" class="small f-ink">// works and fails simultaneously</text>' % (BAR_X, BAR_Y + 44),
        "</g>",
    ])


def cat(xs, ys):
    pupils = "".join(
        '<ellipse cx="%d" cy="%d" rx="%s" ry="%s" class="f-pupil"/>' % (side, EYE_Y, PUPIL_RX, PUPIL_RY)
        for side in (-12, 12))
    tracking = animate(
        "transform", ["%s,%s" % tuple(num(v) for v in pupil_offset(x, y)) for x, y in zip(xs, ys)],
        kind="translate")
    static_x, static_y, _ = project(*STATIC_STATE)
    static_offset = "%s,%s" % tuple(num(v) for v in pupil_offset(CX + static_x, CY + static_y))
    return "\n".join([
        '<g transform="translate(%d %d) scale(%s)">' % (CAT_X, CAT_Y, CAT_SCALE),
        '<ellipse cx="0" cy="72" rx="50" ry="6" class="f-ink" opacity=".18"/>',
        '<g class="tail" fill="none" stroke-linecap="round" stroke-width="12">',
        '<path d="M-26,62 C-62,64 -80,34 -62,6" class="s-fur"/>',
        '<path d="M-68,22 C-69,15 -67,10 -62,6" class="s-dark"/>',
        "</g>",
        '<path d="M-36,70 C-44,26 -24,-2 0,-2 C24,-2 44,26 36,70 Z" class="f-fur"/>',
        '<ellipse cx="0" cy="44" rx="14" ry="22" class="f-cream"/>',
        '<ellipse cx="-13" cy="67" rx="10" ry="6" class="f-cream"/>',
        '<ellipse cx="13" cy="67" rx="10" ry="6" class="f-cream"/>',
        '<path d="M-29,-30 L-23,-61 L-4,-42 Z" class="f-fur"/>',
        '<path d="M-23,-37 L-21,-53 L-11,-43 Z" class="f-pink"/>',
        '<g class="ear">',
        '<path d="M29,-30 L23,-61 L4,-42 Z" class="f-fur"/>',
        '<path d="M23,-37 L21,-53 L11,-43 Z" class="f-pink"/>',
        "</g>",
        '<ellipse cx="0" cy="-20" rx="32" ry="26" class="f-fur"/>',
        '<path d="M-7,-44 v7 M0,-46 v9 M7,-44 v7" class="s-dark" fill="none" stroke-width="3" stroke-linecap="round"/>',
        '<ellipse cx="-12" cy="%d" rx="%s" ry="%s" class="f-cream"/>' % (EYE_Y, EYE_RX, EYE_RY),
        '<ellipse cx="12" cy="%d" rx="%s" ry="%s" class="f-cream"/>' % (EYE_Y, EYE_RX, EYE_RY),
        '<g class="moving"><g>%s%s</g></g>' % (tracking, pupils),
        '<g class="static"><g transform="translate(%s)">%s</g></g>' % (static_offset, pupils),
        '<ellipse cx="-12" cy="%d" rx="%s" ry="%s" class="lid f-fur"/>' % (EYE_Y, EYE_RX + 0.6, EYE_RY + 0.6),
        '<ellipse cx="12" cy="%d" rx="%s" ry="%s" class="lid f-fur"/>' % (EYE_Y, EYE_RX + 0.6, EYE_RY + 0.6),
        '<path d="M-3.5,-12 h7 l-3.5,4 Z" class="f-pink"/>',
        '<path d="M0,-8 v3 M-5,-4 q2.5,3 5,-1 q2.5,4 5,1" class="s-dark" fill="none" stroke-width="1.4" stroke-linecap="round"/>',
        '<path d="M-17,-10 l-22,-4 M-17,-7 l-22,3 M17,-10 l22,-4 M17,-7 l22,3" class="s-ink" fill="none" stroke-width="1" stroke-linecap="round"/>',
        "</g>",
    ])


def build_svg(scheme="auto", layout="wide"):
    if layout not in SIZES:
        raise ValueError("unknown layout %r: use one of %s" % (layout, ", ".join(SIZES)))
    width, height = SIZES[layout]
    states = trajectory()
    thetas = [theta for theta, _ in states]
    projected = [project(theta, phi) for theta, phi in states]
    xs = [CX + x for x, _, _ in projected]
    ys = [CY + y for _, y, _ in projected]
    depths = [depth for _, _, depth in projected]

    # Fraction of the orbit's drawn length covered at each sample, so the comet tail
    # (a dash sliding along the path) stays glued to the vector tip.
    travelled = [0.0]
    for i in range(1, len(xs)):
        travelled.append(travelled[-1] + math.hypot(xs[i] - xs[i - 1], ys[i] - ys[i - 1]))
    offsets = [length / travelled[-1] for length in travelled]

    return "\n".join([
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %d %d" width="%d" height="%d" '
        'role="img" aria-labelledby="hero-title hero-desc">' % (width, height, width, height),
        "<!-- Generated by scripts/build_hero.py in the KevinArce/KevinArce repository. "
        "Edit that script, not this file. -->",
        '<title id="hero-title">An orange cat watches a qubit on a Bloch sphere</title>',
        '<desc id="hero-desc">A state vector spirals between |0⟩, labelled works, and |1⟩, labelled '
        "fails, while the cat follows it with its eyes. The caption reads: |code⟩ = α|works⟩ + "
        "β|fails⟩, works and fails simultaneously.</desc>",
        "<style>",
        palette_css(scheme) + STYLE + "</style>",
        "<defs>",
        '<linearGradient id="state" gradientUnits="userSpaceOnUse" x1="0" y1="%d" x2="0" y2="%d">'
        '<stop offset="0" class="stop-blue"/><stop offset="1" class="stop-red"/></linearGradient>'
        % (CY - R, CY + R),
        '<radialGradient id="glass" cx="35%" cy="30%" r="75%">'
        '<stop offset="0" class="stop-blue" stop-opacity=".26"/>'
        '<stop offset="1" class="stop-red" stop-opacity=".14"/></radialGradient>',
        "</defs>",
        cat(xs, ys),
        sphere(),
        state_vector(xs, ys, depths, offsets),
        readout(thetas, READOUT_OFFSET[layout]),
        "</svg>",
        "",
    ])


def main(argv=None):
    args = sys.argv[1:] if argv is None else argv
    if not args:
        out, svg = OUT, build_svg()
    elif len(args) == 2 and args[0] == "--site":
        out, svg = Path(args[1]), build_svg(scheme="dark", layout="stacked")
    else:
        raise SystemExit(__doc__)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(svg, encoding="utf-8")
    print("wrote %s (%d bytes)" % (out, out.stat().st_size))


if __name__ == "__main__":
    main()

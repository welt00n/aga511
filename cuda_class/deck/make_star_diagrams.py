"""Draws the diagrams of part 2 (the star) into parts/20_estrela.html, each between <!-- diagram NAME --> and
<!-- end diagram -->, so the slides' text can be edited by hand. Every curve is computed from its formula.
Run: python3 make_star_diagrams.py, then python3 build_deck.py
For the TCD, in WSL: python3 make_star_diagrams.py --png ../../tcd/figures (each diagram as a PNG, through Edge;
--pdf gives vector PDFs instead)"""
import math
import os
import re
import subprocess
import sys
import tempfile

PART = os.path.join(os.path.dirname(os.path.abspath(__file__)), "parts", "20_estrela.html")
EDGE = "/mnt/c/Program Files (x86)/Microsoft/Edge/Application/msedge.exe"
MARKED = re.compile(r"(<!-- diagram (\w+) -->)(.*?)(<!-- end diagram -->)", re.S)
ARROW = ' marker-end="url(#arrow)"'


def f(value):
    return f"{value:.1f}"


def svg(width, height, shown_width, body):
    return (f'<svg class="d big-labels" viewBox="0 0 {width} {height}" width="{shown_width}">\n      '
            + "\n      ".join(body) + "\n    </svg>")


def text(x, y, content, classes="small"):
    return f'<text class="{classes}" x="{f(x)}" y="{f(y)}">{content}</text>'


def line(x1, y1, x2, y2, classes="line", extra=""):
    return f'<line class="{classes}" x1="{f(x1)}" y1="{f(y1)}" x2="{f(x2)}" y2="{f(y2)}"{extra}/>'


def path(points):
    return "M" + " L".join(f"{f(x)} {f(y)}" for x, y in points)


def subscript(letter):
    return f'<tspan dy="5" font-size="12">{letter}</tspan><tspan dy="-5">​</tspan>'


def inverse():
    x0, x1, y0, y1 = 60, 440, 330, 70
    px = lambda x: x0 + (x1 - x0) * x
    py = lambda p: y0 - (y0 - y1) * p
    cdf = lambda x: 3 * x * x - 2 * x ** 3

    def solve(xi):
        low, high = 0.0, 1.0
        for _ in range(60):
            middle = (low + high) / 2
            low, high = (middle, high) if cdf(middle) < xi else (low, middle)
        return (low + high) / 2

    body = [line(x0, y0, x1 + 30, y0, extra=ARROW), line(x0, y0, x0, y1 - 35, extra=ARROW),
            line(x0, y1, x1, y1, "line-muted dashed")]
    for k in range(1, 10):
        if k == 7:
            continue
        x, y = px(solve(k / 10)), py(k / 10)
        body += [f'<path class="line-muted" d="M{x0} {f(y)} H{f(x)} V{y0}" opacity="0.6"/>',
                 f'<circle class="dot-device" cx="{f(x)}" cy="{y0}" r="5"/>', line(x0 - 8, y, x0, y)]
    curve = path((px(i / 80), py(cdf(i / 80))) for i in range(81))
    x, y = px(solve(0.7)), py(0.7)
    body += [f'<path class="line-device" d="{curve}" stroke-width="3.5"/>',
             f'<path class="line-host" d="M{x0} {f(y)} H{f(x)} V{y0 - 9}" marker-end="url(#arrow-host)"/>',
             f'<circle class="dot-host" cx="{f(x)}" cy="{y0}" r="6"/>', line(x0 - 8, y, x0, y, "line-host"),
             text(x0 - 14, y + 7, "ξ", "bold host-ink end"), text(x, y0 + 30, "x" + subscript("s"), "bold host-ink mid"),
             text(x0 - 14, y0 + 6, "0", "small end muted"), text(x0 - 14, y1 + 6, "1", "small end muted"),
             text(x1 - 4, y1 + 46, "P(x)", "bold device-ink end"), text(x1 + 40, y0 + 6, "x", "small"),
             text(x0 + 12, y1 - 32, "ξ uniforme em [0, 1]", "small muted"),
             text((x0 + x1) / 2, y0 + 64, "os x se acumulam onde p(x) é grande", "small muted mid")]
    return svg(500, 400, 500, body)


def zones():
    cx, cy, radius, tilt = 200, 235, 180, 0.22

    def rim(height):
        r = math.sqrt(radius ** 2 - height ** 2)
        return cx - r, cx + r, cy - height, r, tilt * r

    def band(low, high):
        left_top, right_top, y_top, r_top, e_top = rim(high)
        left_low, right_low, y_low, r_low, e_low = rim(low)
        return (f"M{f(left_top)} {f(y_top)} A{f(r_top)} {f(e_top)} 0 0 0 {f(right_top)} {f(y_top)} "
                f"A{radius} {radius} 0 0 1 {f(right_low)} {f(y_low)} "
                f"A{f(r_low)} {f(e_low)} 0 0 1 {f(left_low)} {f(y_low)} "
                f"A{radius} {radius} 0 0 1 {f(left_top)} {f(y_top)} Z")

    def back(height):
        left, right, y, r, e = rim(height)
        return f'<path class="line-muted dashed" d="M{f(left)} {f(y)} A{f(r)} {f(e)} 0 0 1 {f(right)} {f(y)}"/>'

    bands = [(-22, 22), (118, 162)]
    body = [f'<circle class="star-fill" cx="{cx}" cy="{cy}" r="{radius}"/>',
            line(cx, cy + radius, cx, cy - radius - 28, "line-muted dashed", ' marker-end="url(#arrow-muted)"'),
            text(cx + 10, cy - radius - 22, "z", "small muted")]
    bracket = cx + radius + 26
    for low, high in bands:
        middle = (low + high) / 2
        edge = cx + math.sqrt(radius ** 2 - middle ** 2)
        body += [back(high), back(low), f'<path class="device" d="{band(low, high)}" opacity="0.92"/>',
                 line(edge + 4, cy - middle, bracket - 8, cy - middle, "line-muted dashed"),
                 f'<path class="line" d="M{bracket - 6} {f(cy - high)} H{bracket} V{f(cy - low)} H{bracket - 6}"/>',
                 text(bracket + 10, cy - middle - 4, "Δz", "bold"),
                 text(bracket + 10, cy - middle + 18, "área 2πR Δz", "small")]
    body.append(text(260, cy + radius + 34, "mesma altura, mesma área: z uniforme é a esfera uniforme", "small muted mid"))
    return svg(520, 460, 490, body)


def mixture():
    x0, x1, y0, y1, top, w = 70, 390, 300, 60, 2.4, 0.6
    px = lambda mu: x0 + (x1 - x0) * mu
    py = lambda p: y0 - (y0 - y1) * p / top
    mus = [i / 60 for i in range(61)]
    lower = [(px(mu), py(w * 2 * mu)) for mu in mus]
    upper = [(px(mu), py(w * 2 * mu + (1 - w) * 3 * mu * mu)) for mu in mus]
    body = [f'<path class="device" d="{path([(px(0), py(0))] + lower + [(px(1), py(0))])} Z"/>',
            f'<path class="host" d="{path(upper + lower[::-1])} Z"/>',
            f'<path class="line" d="{path(upper)}" stroke-width="3"/>',
            line(x0, y0, x1 + 25, y0, extra=ARROW), line(x0, y0, x0, y1 - 30, extra=ARROW),
            text(x1 + 10, py(0.6) + 6, "w · 2μ", "small bold device-ink"),
            text(x1 + 10, py(1.8) + 6, "(1 − w) · 3μ²", "small bold host-ink"),
            text(x0, y0 + 24, "0", "small mid"), text(x1, y0 + 24, "1", "small mid"),
            text(x0, y0 + 44, "rasante", "tiny mid muted"), text(x1, y0 + 44, "normal", "tiny mid muted"),
            text((x0 + x1) / 2, y0 + 44, "μ = cos θ", "small mid"),
            text(x0 + 12, y1 - 30, "p(μ) com a = 1: w = 0,6", "small muted")]
    return svg(520, 360, 470, body)


def basis():
    ox, oy, radius, length = 150, 330, 200, 150
    polar, tilt = math.radians(45), math.radians(35)
    normal = (math.sin(polar), -math.cos(polar))
    south = (math.cos(polar), math.sin(polar))
    photon = tuple(math.cos(tilt) * n + math.sin(tilt) * s for n, s in zip(normal, south))
    px, py = ox + radius * normal[0], oy + radius * normal[1]
    at = lambda vector, size: (px + size * vector[0], py + size * vector[1])
    on_sphere = lambda degrees: (ox + radius * math.sin(math.radians(degrees)), oy - radius * math.cos(math.radians(degrees)))
    start, end = on_sphere(5), on_sphere(100)
    cone = at(normal, length * math.cos(tilt))
    cone_radius = length * math.sin(tilt)
    far = (cone[0] - cone_radius * south[0], cone[1] - cone_radius * south[1])
    normal_tip, south_tip, photon_tip = at(normal, 165), at(south, 95), at(photon, length)
    arc_start, arc_end = at(normal, 50), at(photon, 50)
    half = (normal[0] + photon[0], normal[1] + photon[1])
    label = at((half[0] / math.hypot(*half), half[1] / math.hypot(*half)), 70)
    body = [f'<path class="line" d="M{f(start[0])} {f(start[1])} A{radius} {radius} 0 0 1 {f(end[0])} {f(end[1])}"/>',
            line(ox, oy, px, py, "line-muted dashed"), f'<circle class="dot-ink" cx="{ox}" cy="{oy}" r="4"/>',
            text(ox, oy + 24, "centro", "tiny mid muted"),
            f'<ellipse class="line-muted dashed" cx="{f(cone[0])}" cy="{f(cone[1])}" rx="{f(cone_radius)}" ry="24" '
            f'transform="rotate(45 {f(cone[0])} {f(cone[1])})"/>',
            line(px, py, *normal_tip, extra=ARROW), line(px, py, *south_tip, extra=ARROW),
            line(px, py, *photon_tip, "line-host", ' stroke-width="3.5" marker-end="url(#arrow-host)"'),
            f'<path class="line-thin" d="M{f(arc_start[0])} {f(arc_start[1])} A50 50 0 0 1 {f(arc_end[0])} {f(arc_end[1])}"/>',
            f'<circle fill="white" stroke="#1b1b1b" stroke-width="2" cx="{f(px)}" cy="{f(py)}" r="8"/>',
            f'<circle class="dot-ink" cx="{f(px)}" cy="{f(py)}" r="3"/>',
            text(px - 16, py + 22, "P", "bold end"),
            text(normal_tip[0] + 8, normal_tip[1] - 4, "n̂ (normal)", "small bold"),
            text(south_tip[0] + 8, south_tip[1] + 16, "ê" + subscript("θ") + " (sul)", "small bold"),
            text(photon_tip[0] + 8, photon_tip[1] + 6, "ŝ", "bold host-ink"),
            text(label[0] + 4, label[1] + 6, "θ′", "small"),
            text(far[0] - 12, far[1] - 4, "φ′ = 2πξ", "small end"),
            text(20, 420, "em P, ê" + subscript("φ") + " (leste) sai do papel", "small muted")]
    return svg(520, 430, 480, body)


def spot():
    ox, oy, radius, umbra, penumbra, edge = 240, 380, 300, 17, 35, 52

    def point(degrees, r=radius):
        angle = math.radians(degrees)
        return ox + r * math.sin(angle), oy - r * math.cos(angle)

    def arc(start, end, r=radius):
        (xa, ya), (xb, yb) = point(start, r), point(end, r)
        return f"M{f(xa)} {f(ya)} A{r} {r} 0 0 1 {f(xb)} {f(yb)}"

    c, p = point(0), point(penumbra)
    chord = (p[0] - c[0], p[1] - c[1])
    inward = (-chord[1] / math.hypot(*chord), chord[0] / math.hypot(*chord))
    middle = ((c[0] + p[0]) / 2 + 30 * inward[0], (c[1] + p[1]) / 2 + 30 * inward[1])
    alpha = point(penumbra / 2, 92)
    body = [f'<path class="star-fill" d="{arc(-edge, edge)} Z" style="stroke: none"/>',
            f'<path class="line" d="{arc(-edge, edge)}"/>',
            f'<path d="{arc(-penumbra, penumbra, radius + 6)}" fill="none" stroke="#b79f6e" stroke-width="10"/>',
            f'<path d="{arc(-umbra, umbra, radius + 6)}" fill="none" stroke="#6b5a3a" stroke-width="10"/>',
            line(ox, oy, *c, "line-muted"), line(ox, oy, *p, "line-muted"),
            f'<path class="line-thin" d="{arc(0, penumbra, 70)}"/>',
            line(*c, *p, "line-host", ' stroke-width="3"'),
            f'<circle class="dot-ink" cx="{f(c[0])}" cy="{f(c[1])}" r="5"/>',
            f'<circle class="dot-host" cx="{f(p[0])}" cy="{f(p[1])}" r="6"/>',
            f'<circle class="dot-ink" cx="{ox}" cy="{oy}" r="4"/>',
            text(c[0] - 10, c[1] + 26, "ĉ", "bold end"), text(p[0] + 12, p[1] + 4, "P", "bold host-ink"),
            text(*middle, "|P − ĉ|", "small bold host-ink mid"), text(alpha[0] + 2, alpha[1] + 6, "α", "small"),
            text(ox + 12, oy + 6, "O", "small muted"),
            text(ox, point(0, radius + 22)[1], "umbra", "small bold mid"),
            text(*point(-26, radius + 24), "penumbra", "small bold mid"),
            text(40, 250, "umbra: não sai", "small"), text(40, 274, "penumbra: sai com 0,6", "small"),
            text(40, 298, "corda² = 2(1 − cos α)", "small bold"),
            text(480, 420, "ângulos fora de escala", "tiny muted end")]
    return svg(500, 430, 460, body)


def sky():
    left, top, side, cells, y2, z2 = 70, 40, 260, 8, 0.35, 0.55
    cell = side / cells
    cx, cy = left + side / 2, top + side / 2
    grid = " ".join([f"M{f(left + i * cell)} {top}V{top + side}" for i in range(1, cells)]
                    + [f"M{left} {f(top + i * cell)}H{left + side}" for i in range(1, cells)])
    ix, iy = int((y2 + 1) / 2 * cells), int((z2 + 1) / 2 * cells)
    x, y = left + (y2 + 1) / 2 * side, top + side - (z2 + 1) / 2 * side
    body = [f'<rect class="paper" x="{left}" y="{top}" width="{side}" height="{side}"/>',
            f'<circle class="star-fill" cx="{f(cx)}" cy="{f(cy)}" r="{f(side / 2)}"/>',
            f'<path class="line-muted" d="{grid}" opacity="0.7"/>',
            f'<rect class="device-solid" x="{f(left + ix * cell)}" y="{f(top + side - (iy + 1) * cell)}" '
            f'width="{f(cell)}" height="{f(cell)}" opacity="0.85"/>',
            line(left - 12, cy, left + side + 25, cy, "line-thin", ARROW),
            line(cx, top + side + 12, cx, top - 25, "line-thin", ARROW),
            f'<circle class="dot-host" cx="{f(x)}" cy="{f(y)}" r="5"/>',
            line(x + 6, y - 6, left + side + 8, top + 22, "line-thin"),
            text(left + side + 12, top + 22, "(y″, z″)", "small bold host-ink"),
            text(left + side + 30, cy + 6, "y″", "bold"), text(cx + 8, top - 16, "z″", "bold"),
            text(left, top + side + 24, "−1", "small mid"), text(left + side, top + side + 24, "1", "small mid"),
            text(cx, top + side + 52, "o plano do céu: o disco no quadrado [−1, 1]²", "small mid"),
            text(cx, top + side + 74, f"o pixel (i{subscript('x')}, i{subscript('y')}) = ({ix}, {iy}), num quadro de 8 × 8", "small mid muted"),
            text(cx, top + side + 96, "x″ aponta para o observador", "small mid muted")]
    return svg(420, 410, 380, body)


def stack():
    side, offset, frames, x0, y0, cells = 190, 22, 5, 40, 170, 10
    cell = side / cells
    body = [f'<rect class="paper" x="{x0 + k * offset}" y="{y0 - k * offset}" width="{side}" height="{side}"/>'
            for k in reversed(range(frames))]
    grid = " ".join([f"M{f(x0 + i * cell)} {y0}V{y0 + side}" for i in range(1, cells)]
                    + [f"M{x0} {f(y0 + i * cell)}H{x0 + side}" for i in range(1, cells)])
    back = (x0 + (frames - 1) * offset, y0 - (frames - 1) * offset)
    body += [f'<circle class="star-fill" cx="{x0 + side / 2}" cy="{y0 + side / 2}" r="{side / 2 - 10}"/>',
             f'<path class="line-muted" d="{grid}" opacity="0.55"/>',
             f'<rect class="device-solid" x="{f(x0 + 6 * cell)}" y="{f(y0 + 3 * cell)}" width="{f(cell)}" height="{f(cell)}"/>',
             text(x0 + 7 * cell + 6, y0 + 3 * cell - 4, "+1", "bold device-ink"),
             line(x0 + side + 10, y0 + side - 6, back[0] + side + 10, back[1] + side - 6, "line-muted", ' marker-end="url(#arrow-muted)"'),
             text(x0 + side / 2, y0 + side + 28, "quadro 0", "small mid"),
             text(back[0] + side / 2, back[1] - 12, "quadro 299", "small mid muted"),
             text(back[0] + side + 22, back[1] + side - 40, "os quadros:", "small"),
             text(back[0] + side + 22, back[1] + side - 18, "o azimute", "small"),
             text(x0, 30, "um observador = uma pilha (× 4)", "small muted")]
    return svg(440, 400, 400, body)


DIAGRAMS = {"inverse": inverse, "zones": zones, "mixture": mixture, "basis": basis, "spot": spot, "sky": sky, "stack": stack}


def redraw(page):
    names = sorted(match.group(2) for match in MARKED.finditer(page))
    if names != sorted(DIAGRAMS):
        sys.exit(f"{PART}: found the diagrams {names}, expected {sorted(DIAGRAMS)}")
    return MARKED.sub(lambda match: match.group(1) + DIAGRAMS[match.group(2)]() + match.group(4), page)


def export(folder, kind):
    """Prints each diagram, alone on a page of its own size, to folder/diagrama_NAME.pdf (kind "pdf") or to a PNG at
    three times the size (kind "png"), with Edge (headless), for the TCD. The page carries the deck's style.css and the
    arrow markers of parts/_top.html, so it looks as on the slide."""
    deck = os.path.dirname(PART).rsplit(os.sep, 1)[0]
    with open(os.path.join(deck, "style.css"), encoding="utf-8") as file:
        css = file.read()
    with open(os.path.join(deck, "parts", "_top.html"), encoding="utf-8") as file:
        markers = re.search(r'<svg width="0".*?</svg>', file.read(), re.S).group(0)
    windows = lambda path: subprocess.run(["wslpath", "-w", path], capture_output=True, text=True, check=True).stdout.strip()
    os.makedirs(folder, exist_ok=True)
    with tempfile.TemporaryDirectory() as scratch:
        for name, draw in DIAGRAMS.items():
            drawing = draw()
            width, height = map(int, re.search(r'viewBox="0 0 (\d+) (\d+)"', drawing).groups())
            drawing = re.sub(r'width="\d+"', f'width="{width}" height="{height}"', drawing, count=1)
            page = (f'<!doctype html><html><head><meta charset="utf-8"><style>{css}\n'
                    f'@page {{ size: {width}px {height}px; margin: 0 }}\n'
                    f'html, body {{ margin: 0; padding: 0; width: {width}px; height: {height}px; overflow: hidden; '
                    f'background: white }}\n.d {{ margin: 0 }}\n</style></head><body>{markers}{drawing}</body></html>')
            source = os.path.join(scratch, name + ".html")
            with open(source, "w", encoding="utf-8") as file:
                file.write(page)
            target = os.path.join(folder, f"diagrama_{name}.{kind}")
            url = windows(source).replace("\\", "/")
            url = "file:" + url if url.startswith("//") else "file:///" + url
            if kind == "pdf":
                options = ["--no-pdf-header-footer", "--print-to-pdf-no-header", f"--print-to-pdf={windows(target)}"]
            else:
                options = ["--hide-scrollbars", "--force-device-scale-factor=3", f"--window-size={width},{height}",
                           f"--screenshot={windows(target)}"]
            subprocess.run([EDGE, "--headless", "--disable-gpu", *options, url], capture_output=True, check=True)
            print(f"{target}: {width} × {height}")


def main():
    if len(sys.argv) == 3 and sys.argv[1] in ("--pdf", "--png"):
        export(os.path.abspath(sys.argv[2]), sys.argv[1][2:])
        return
    with open(PART, encoding="utf-8") as source:
        page = source.read()
    with open(PART, "w", encoding="utf-8") as target:
        target.write(redraw(page))
    print(f"{PART}: {len(DIAGRAMS)} diagrams drawn")


if __name__ == "__main__":
    main()

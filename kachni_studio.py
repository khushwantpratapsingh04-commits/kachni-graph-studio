#!/usr/bin/env python3
"""Kachni Graph Studio: printable A4 practice sheets for hatched borders.

Plain coordinate geometry, Python standard library only.
"""
import argparse
import math
import os
import sys
import tempfile
import xml.etree.ElementTree as ET

SVG_NS = "http://www.w3.org/2000/svg"

# A4 landscape. The viewBox is in points: 1 unit = 297 / 842 mm = 0.353 mm.
PAGE_W, PAGE_H = 842, 595
MARGIN = 36                       # about 12.7 mm
CELL_W, HALF_H = 100, 60
INNER_PAD, OUTER_PAD = 6, 12      # gaps for the two border lines
ROW_MIDS = (140, 310, 480)        # vertical centre of each step
MAX_REPEATS = (PAGE_W - 2 * MARGIN - 2 * OUTER_PAD) // CELL_W
PRESETS = {"beginner": 10.0, "fine": 6.0}
MOTIFS = ("diamond", "lotus_petal")
HATCHES = ("vertical", "diagonal")
STEPS = ("Step 1: Double Border", "Step 2: Motif Frame",
         "Step 3: Parallel Hatching")


# ---------- geometry (u, v are measured from the motif centre) ----------

def vertical_segments(motif, a, b, spacing):
    """Vertical chords at u = +/-spacing, +/-2*spacing, ..."""
    segments = []
    n = 1
    while n * spacing < a - 1e-9:
        d = n * spacing
        if motif == "diamond":
            v = b * (1 - d / a)
        else:
            v = b * math.sqrt(1 - d / a)
        for u in (-d, d):
            segments.append((u, -v, u, v))
        n += 1
    return sorted(segments)


def diagonal_segments(motif, a, b, spacing):
    """Chords on the lines u/a - v/b = k.

    These are parallel to the edge from the top tip to the right corner
    (for the petal: parallel to that straight chord, as the edge is curved).
    Neighbouring lines are exactly `spacing` apart, measured at right angles.
    """
    dk = spacing * math.hypot(a, b) / (a * b)
    k_max = 1.0 if motif == "diamond" else 1.25
    count = int(k_max / dk) + 1
    segments = []
    for n in range(-count, count + 1):
        k = n * dk
        if abs(k) >= k_max - 1e-9:
            continue
        if motif == "diamond":
            p1, p2 = (k - 1) / 2, (k + 1) / 2
        else:
            # p = u/a, q = v/b = p - k, boundary |p| + q*q = 1
            if k > 1:
                p1 = (2 * k - 1 - math.sqrt(5 - 4 * k)) / 2
            else:
                p1 = (2 * k + 1 - math.sqrt(4 * k + 5)) / 2
            if k < -1:
                p2 = (2 * k + 1 + math.sqrt(4 * k + 5)) / 2
            else:
                p2 = (2 * k - 1 + math.sqrt(5 - 4 * k)) / 2
        segments.append((a * p1, b * (p1 - k), a * p2, b * (p2 - k)))
    return segments


def hatch_segments(motif, hatch, a, b, spacing):
    make = vertical_segments if hatch == "vertical" else diagonal_segments
    return make(motif, a, b, spacing)


# ---------- SVG ----------

def fmt(value):
    return "%.9f" % value


def line(x1, y1, x2, y2, extra=""):
    return '<line x1="%s" y1="%s" x2="%s" y2="%s"%s/>' % (
        fmt(x1), fmt(y1), fmt(x2), fmt(y2), extra)


def frame_path(motif, cx, cy, a, b):
    top, bottom = cy - b, cy + b
    if motif == "diamond":
        d = "M %g %g L %g %g L %g %g L %g %g Z" % (
            cx, top, cx + a, cy, cx, bottom, cx - a, cy)
    else:
        # A quadratic Bezier with control point 2a out is exactly the parabola.
        d = "M %g %g Q %g %g %g %g Q %g %g %g %g Z" % (
            cx, top, cx + 2 * a, cy, cx, bottom, cx - 2 * a, cy, cx, top)
    return '<path class="frame" d="%s"/>' % d


def build_svg(motif="diamond", hatch="vertical", spacing=10.0, repeats=6):
    if motif not in MOTIFS or hatch not in HATCHES:
        raise ValueError("unknown motif or hatch")
    if not 1 <= repeats <= MAX_REPEATS:
        raise ValueError("repeats must be from 1 to %d" % MAX_REPEATS)
    if not 2 <= spacing <= 25:
        raise ValueError("spacing must be from 2 to 25")

    a, b = CELL_W / 2, HALF_H
    width = repeats * CELL_W
    left = (PAGE_W - width) / 2
    title = "Kachni practice: %s, %s hatching, spacing %g units (%.1f mm)" % (
        motif.replace("_", " "), hatch, spacing, spacing * 297 / PAGE_W)
    out = [
        '<?xml version="1.0" encoding="UTF-8"?>',
        '<svg xmlns="%s" version="1.1" width="297mm" height="210mm" '
        'viewBox="0 0 %d %d">' % (SVG_NS, PAGE_W, PAGE_H),
        "<style type=\"text/css\">"
        "line,path,rect{stroke:#111;fill:none;stroke-width:0.8}"
        ".border{stroke-width:1.4}"
        ".axis{stroke:#888;stroke-width:0.5;stroke-dasharray:4 3}"
        "text{font-family:sans-serif;font-size:11px;fill:#111}"
        "</style>",
        '<text x="%d" y="40">%s</text>' % (MARGIN, title),
    ]

    for step, (label, mid) in enumerate(zip(STEPS, ROW_MIDS), start=1):
        out.append('<text x="%g" y="%g">%s</text>'
                   % (left - OUTER_PAD, mid - b - OUTER_PAD - 6, label))
        for pad in (INNER_PAD, OUTER_PAD):
            out.append(
                '<rect class="border" x="%g" y="%g" width="%g" height="%g"/>'
                % (left - pad, mid - b - pad, width + 2 * pad,
                   2 * b + 2 * pad))
        if step == 1:
            continue
        out.append(line(left, mid, left + width, mid, ' class="axis"'))
        for i in range(repeats):
            cx = left + i * CELL_W + a
            out.append(line(cx, mid - b, cx, mid + b, ' class="axis"'))
            out.append(frame_path(motif, cx, mid, a, b))
            if step == 3:
                out.append('<g class="hatch" id="cell-%d">' % i)
                for u1, v1, u2, v2 in hatch_segments(motif, hatch, a, b,
                                                     spacing):
                    out.append(line(cx + u1, mid + v1, cx + u2, mid + v2))
                out.append("</g>")

    bar = 50 * PAGE_W / 297
    out.append(line(MARGIN, 572, MARGIN + bar, 572))
    out.append('<text x="%g" y="576">This line should measure 50 mm. '
               'Print at 100%% (actual size).</text>' % (MARGIN + bar + 8))
    out.append("</svg>")
    return "\n".join(out) + "\n"


def write_svg(path, svg):
    with open(path, "w", encoding="utf-8") as handle:
        handle.write(svg)


# ---------- self-test ----------

def level(motif, u, v, a, b):
    """Less than 1 is inside, 1 is on the boundary, more than 1 is outside."""
    q = abs(v) / b
    return abs(u) / a + (q if motif == "diamond" else q * q)


def check_segment(motif, seg, a, b, tol=1e-6):
    """Both ends on the boundary, everything between them inside."""
    u1, v1, u2, v2 = seg
    ends_ok = all(abs(level(motif, u, v, a, b) - 1) <= tol
                  for u, v in ((u1, v1), (u2, v2)))
    inside = all(
        level(motif, u1 + (u2 - u1) * t, v1 + (v2 - v1) * t, a, b) < 1
        for t in (i / 20 for i in range(1, 20)))
    return ends_ok and inside


def self_test():
    """Check the numbers actually written into the SVG file."""
    a, b = CELL_W / 2, HALF_H
    ns = "{%s}" % SVG_NS
    failures, checked = [], 0

    with tempfile.TemporaryDirectory() as folder:
        path = os.path.join(folder, "sheet.svg")
        for motif in MOTIFS:
            for hatch in HATCHES:
                for spacing in (2, 3, 6, 7.3, 10, 25):
                    for repeats in (1, 6, MAX_REPEATS):
                        case = (motif, hatch, spacing, repeats)
                        write_svg(path, build_svg(*case))
                        root = ET.parse(path).getroot()
                        if root.tag != ns + "svg":
                            failures.append((case, "namespace"))
                        groups = root.findall(ns + "g")
                        if len(groups) != repeats:
                            failures.append((case, "cell count"))
                        left = (PAGE_W - repeats * CELL_W) / 2
                        for group in groups:
                            i = int(group.get("id").split("-")[1])
                            cx, cy = left + i * CELL_W + a, ROW_MIDS[2]
                            offsets = []
                            for el in group:
                                x1, y1, x2, y2 = (float(el.get(n)) for n in
                                                  ("x1", "y1", "x2", "y2"))
                                seg = (x1 - cx, y1 - cy, x2 - cx, y2 - cy)
                                checked += 1
                                if not check_segment(motif, seg, a, b):
                                    failures.append((case, seg))
                                # signed distance of the line from the centre
                                if hatch == "vertical":
                                    offsets.append(seg[0])
                                else:
                                    k = seg[0] / a - seg[1] / b
                                    offsets.append(k / math.hypot(1 / a, 1 / b))
                            offsets.sort()
                            for p, q in zip(offsets, offsets[1:]):
                                # vertical: the centre axis is left unhatched
                                gap = spacing
                                if hatch == "vertical" and p < 0 < q:
                                    gap = 2 * spacing
                                if abs(q - p - gap) > 1e-6:
                                    failures.append((case, "spacing"))

    # The checker itself must reject bad segments.
    for bad in ((0, -b - 1, 0, b), (0, -b / 2, 0, b / 2)):
        if check_segment("diamond", bad, a, b):
            failures.append(("checker accepted", bad))

    if failures:
        print("FAIL: %d problem(s), first: %r" % (len(failures), failures[0]))
        return 1
    print("PASS: %d hatch segments checked" % checked)
    return 0


# ---------- command line ----------

def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Make an A4 kachni border practice sheet (SVG).")
    parser.add_argument("--motif", choices=MOTIFS, default="diamond")
    parser.add_argument("--hatch", choices=HATCHES, default="vertical")
    size = parser.add_mutually_exclusive_group()
    size.add_argument("--spacing", type=float,
                      help="units between lines, 2 to 25 (default 10)")
    size.add_argument("--preset", choices=PRESETS,
                      help="beginner = 10 units, fine = 6 units")
    parser.add_argument("--repeats", type=int, default=6,
                        help="motifs per row, 1 to %d" % MAX_REPEATS)
    parser.add_argument("--out", default="kachni_sheet.svg")
    parser.add_argument("--self-test", action="store_true")
    args = parser.parse_args(argv)

    if args.self_test:
        return self_test()
    spacing = args.spacing
    if spacing is None:
        spacing = PRESETS[args.preset or "beginner"]
    try:
        write_svg(args.out,
                  build_svg(args.motif, args.hatch, spacing, args.repeats))
    except (ValueError, OSError) as error:
        parser.error(str(error))
    print("Wrote", args.out)
    return 0


if __name__ == "__main__":
    sys.exit(main())

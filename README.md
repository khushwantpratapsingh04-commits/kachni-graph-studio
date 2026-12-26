# Kachni Graph Studio

A small Python script that makes printable A4 (landscape) SVG practice sheets for
line-hatched borders inspired by the *kachni* style of Mithila/Madhubani painting.

It uses school coordinate geometry and the Python standard library. It is not AI.
The motifs are simplified geometric shapes, not copies of any artist's work or an
authoritative account of the tradition.

## Run

Needs Python 3.8 or newer. Nothing to install.

```bash
python3 kachni_studio.py --out sheet.svg
python3 kachni_studio.py --preset fine --out fine.svg
python3 kachni_studio.py --motif lotus_petal --hatch diagonal --spacing 8 --repeats 5 --out lotus.svg
python3 kachni_studio.py --self-test
```

| Flag | Values | Default |
|---|---|---|
| `--motif` | `diamond`, `lotus_petal` | `diamond` |
| `--hatch` | `vertical`, `diagonal` | `vertical` |
| `--spacing` | 2 to 25 units | 10 |
| `--preset` | `beginner` (10), `fine` (6); use instead of `--spacing` | none |
| `--repeats` | 1 to 7 | 6 |
| `--out` | output path (overwrites an existing file) | `kachni_sheet.svg` |

One unit is about 0.353 mm, so 10 units ≈ 3.5 mm and 6 units ≈ 2.1 mm.
Print at 100% and check that the calibration line measures 50 mm.

## The maths

Measure from the centre of a motif: `u = x - cx`, `v = y - mid_y`.
Half-width `a = 50`, half-height `b = 60`.

**Shapes**

- Diamond: `|u|/a + |v|/b = 1`
- Lotus petal (two parabolas): `|u|/a + (v/b)^2 = 1`

**Vertical hatching**, at `u = ±d` for `d = s, 2s, ...` with `d < a`:

- Diamond: `v = ±b(1 - d/a)`
- Petal: `v = ±b·sqrt(1 - d/a)`

The centre line is left for the dashed symmetry axis.

**Diagonal hatching** uses `p = u/a`, `q = v/b` and the lines `p - q = k`.
Lines are `s` units apart when `k = n·s·sqrt(a² + b²)/(a·b)`, for whole numbers `n`.

- Diamond (`|k| < 1`): `p` runs from `(k-1)/2` to `(k+1)/2`.
- Petal (`|k| < 1.25`): substitute `q = p - k` into `|p| + q² = 1` and solve.
  - Right half (`p ≥ 0`): `p = (2k - 1 ± sqrt(5 - 4k)) / 2`
  - Left half (`p ≤ 0`): `p = (2k + 1 ± sqrt(4k + 5)) / 2`
  - For `-1 ≤ k ≤ 1`, the line runs from the left-half `-` root to the right-half `+` root.
  - For `k > 1` use both right-half roots; for `k < -1` use both left-half roots.

The diamond's diagonal lines are parallel to its upper-right edge. The petal's edge
is curved, so its lines are parallel to the straight chord from the top tip to the
rightmost point.

## What the self-test checks

It writes sheets for every motif and hatch at several spacings and repeat counts,
reads the SVG back, and checks that:

- both ends of each hatch segment are on the boundary (within 1e-6);
- sampled points between the ends are inside (both shapes are convex, so the
  whole segment is inside when its ends are on the boundary);
- neighbouring lines have the requested spacing.

It checks centre lines, not the printed thickness of the ink. It does not check
page appearance or how your printer scales the sheet.

## Limitations compared with a hand-held kalam

- Every line has the same width. A bamboo nib can vary with angle, pressure and ink.
- Lines are perfectly straight and evenly spaced, unlike hand-drawn ones.
- No guidance on grip, stroke direction, stroke order or ink loading.
- Lines end exactly on the outline; a hand may stop short or overshoot.
- Only two motifs, one diagonal direction and no hatching between the border lines.
- Step 3 is a finished model to copy. To practise inside the frames, use the Step 2 row.
- Whether these sheets help anyone learn has not been tested yet.

## Tester log (10 to 15 real sessions)

Record real sessions only. Use initials or codes, with the tester's permission.

| # | Date | Tester code | Experience | Motif / hatch / spacing | Pen or kalam | Minutes | What was hard | Suggested change |
|---|---|---|---|---|---|---|---|---|
| 1 |  |  |  |  |  |  |  |  |
| 2 |  |  |  |  |  |  |  |  |
| 3 |  |  |  |  |  |  |  |  |
| 4 |  |  |  |  |  |  |  |  |
| 5 |  |  |  |  |  |  |  |  |
| 6 |  |  |  |  |  |  |  |  |
| 7 |  |  |  |  |  |  |  |  |
| 8 |  |  |  |  |  |  |  |  |
| 9 |  |  |  |  |  |  |  |  |
| 10 |  |  |  |  |  |  |  |  |
| 11 |  |  |  |  |  |  |  |  |
| 12 |  |  |  |  |  |  |  |  |
| 13 |  |  |  |  |  |  |  |  |
| 14 |  |  |  |  |  |  |  |  |
| 15 |  |  |  |  |  |  |  |  |

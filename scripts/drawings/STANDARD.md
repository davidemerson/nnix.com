# nnix.com drawing standard

Technical drawings for project pages. Line drawings only, fabrication grade, minimal words.

## Build

```
pip install cairosvg cairocffi
python3 scripts/drawings/<project>/build.py
```

Output goes to `static/images/<project>/NN-name.png`. Commit the PNGs and the source.

Fonts are licensed and are not in this repo. Install Futura PT and Berkeley Mono
locally, then `fc-cache -f`. `cad.py` stops if either is missing, so nothing renders in a fallback face.

## Type

- Futura PT for all words: labels, notes, titles, subtitles.
- Berkeley Mono for values: dimensions, angles, stock sizes, hole sizes, thread callouts, counts (×4).
- Berkeley Mono is set at 0.86 of the Futura size so the two read as one size.
- `Sheet.text` finds values in a string and sets only those in mono. `mono=True` forces a whole string; `plain=True` keeps it all Futura (sheet numbers).
- Mixed runs are laid out by measuring with cairo at the 2x raster scale, because cairosvg misplaces tspans under text-anchor.
- Sizes: dimension and leader text 14 to 15 px, view title 22 px, subtitle 15 px.

## Units

- Metal stock in inches, as sold, with the inch mark: 1" sq. tube, 1/8" wall, 1/8" × 1" flat bar, 1/8" plate.
- Everything else in millimeters: lengths, cut lengths, positions, hole locations, heights, wood sizes.
- Every value carries its unit, on the sheet and on the page: 533.5 mm, 1", 1/8", 20°. No bare numbers. `cad.mm` returns the value with " mm".
- Convert from the design value, not from a rounded value. Round to the nearest 0.5 mm (`cad.mm`).
- Metric hardware stays metric and names its unit: M6 × 14 mm, Ø6.6 mm, ≤12 mm.
- Angles in degrees.

## Line and color

| element | spec |
|---|---|
| object line | black, 1.8 px |
| thin / hidden | black, 0.9 px; hidden dashed 6 4 |
| centerline | #555, 0.8 px, dash 18 4 3 4, labeled CL |
| dimension, extension, leader | deep navy #1b2a4e (`cad.NAVY`), 1 px; extension 0.8 px, 3 px gap from the part |
| arrowhead | filled navy, 11 px long, 7.2 px wide |
| section | steel: hatch at -45°, 5 px; wood: hatch at 45°, 7 px |
| floor | black, 2.6 px |
| dimension and leader text | navy, same as its line |

No red. Navy is the only color besides black and the centerline gray.

## Sheets

- One view per image, white ground, sized for the 727 px content column; rasterized at 2x width.
- Title block bottom left: circled sheet number, view name, rule, one-line subtitle.
- Clear space around every title block: nothing (line, dimension, leader, label, extension) comes within 28 px (`cad.CLEAR`) of it. Leave more room under the drawing than the minimum where the sheet allows.
- Nothing comes within 8 px (`cad.MARGIN`) of the sheet edge.
- `Sheet.svg()` checks both and the build stops on any clash, naming the sheet and the element. For layout work, `DRAW_WARN=1` prints the clashes instead of stopping. Grow the sheet or move the title; never shrink the clearance.
- The check sees boxes, not ink. Look at every rendered sheet for labels that cross lines before publishing.
- Draw to scale. State the scale's limits in the subtitle when a break shortens a part.
- Dimension what is built and checked: cut lengths on both faces of a miter, hole centers from a datum, heights from the floor, angles at every miter.
- Leaders name parts in a few words. No sentences.
- Only draw what the design source says. If a value is assumed or derived from a scale drawing, note it on the page, not as fact on the sheet.

## Page

- Zola file `content/projects/YYYY-MM-name.md`, front matter as the other projects.
- Sections: overview (one line and a spec table), drawings, parts, cutlist, other bits, build.
- Images with the `img` shortcode and alt text that carries the key dimensions.
- One line under the overview states the units rule.

# Flip-Top Monitor Desk — Design & Build Sheet

**1600 × 600**, two 27" monitors, on a 160 cm dual-motor sit/stand frame. Rear-hinged lid
inset 120 mm from the back edge; the rear strip stays fixed, the lid stands up to reveal
the screens, and the front skirt swings up as a glare canopy.

**One material: 18 mm (3/4") plywood throughout.** Two 4×8 sheets.

SolidCraft model: tab **"flip-top desk v4"**. `OPEN_ANG` drives the swing — `0 deg` closed,
`-92 deg` open.

**Every part below is measured off the model.** Verified interference-free with
`inspect.interference` at 0°, 30°, 60° and 92°.

---

## 1. Governing dimensions

| | Closed | Open |
|---|---|---|
| Overall length | 1600 | 1600 |
| Overall depth | 600 | 600 |
| Overall height | 873 (lid top) | **1368** |
| Work surface | 735 | 735 |
| Lid depth | 480 | — |
| Rear fixed strip | 120 | — |
| Monitor centre | — | 1126 (391 above the work surface) |
| Monitor top edge | — | 1295 |

**Vertical stack:**

```
 883  ── top of hinge knuckle (rebate it and the top is flush at 873)
 878  ── hinge pin (5 mm above the lid face, 5 mm behind the lid's rear edge)
 873  ── top of lid / top of rear strip
 855  ── underside of lid ── top of cheeks, cavity rear, hinge wall
     │  120 monitor cavity
 735  ── work surface (deck top)
 717  ── deck underside, frame top
   0  ── floor
```

Frame top height needed: **717 mm**.

## 2. Why the geometry is what it is

Each of these was forced by a collision or a mechanism limit.

**The hinge pin is at y = 185, z = 878 — behind and above the lid's rear edge.**
If you put the pin on the joint line at the lid's underside (y 180, z 855), the lid's
rear-top corner swings on an 18 mm radius and passes **through the fixed rear strip** — at
60° that corner sits at (201.7, 867.5), inside the strip. On the top face at y 180 it still
enters the strip between roughly 20° and 88°. Only a pin *behind* the lid's rear edge traces
a circle that stays clear.

**92°, not 90°.** Past vertical, the screens sit at a 2° backward tilt — the ergonomic
sweet spot, top of the screen slightly further away than the bottom. It also guarantees the
lid clears the rear strip at the end of the swing.

**The struts stand 50 mm off the lid on a bracket.** The lid is 18 mm and the strut tube is
18 mm. Run the strut to a ball on the lid's face and the tube lies almost exactly *in* the
plane of the open lid — it cuts the panel along its whole length. The 50 mm standoff lifts
the tube clear: 15 mm of clearance at its closest point.

**The struts' lower balls are at y = 140, not on the hinge wall.** Moving them back toward
the hinge flattens the torque curve, but past about y = 150 the tube is into the lid's rear
corner. y = 140 is the compromise: 15 mm of tube clearance, moment arm falling 123 → 49 mm.

**The hinge is inset 120 mm** so the lid is 480 deep and the rear 120 mm is a fixed strip.
A full-depth 600 lid needs a strut going 195 → 692 mm — a 3.5:1 ratio nothing off the shelf
does. The 480 lid gives **313 → 476 mm, 1.52:1**.

**The front skirt belongs to the lid, not the frame.** A fixed front wall would sit 120 mm
above the work surface, right where your wrists go. On the lid it swings up and away, and
becomes a 120 mm canopy over the screens.

## 3. Cut list

All parts **18 mm (3/4") plywood**. Dimensions in mm, measured off the model.

| # | Part | Qty | L × W | Notes |
|---|---|---|---|---|
| 1 | Deck (work surface) | 1 | 1600 × 600 | single layer, no lamination |
| 2 | Lid | 1 | 1600 × 480 | veneer after hinging |
| 3 | Rear strip (fixed) | 1 | 1600 × 120 | does not hinge |
| 4 | Cavity rear wall | 1 | 1564 × 120 | butts between the cheeks |
| 5 | Hinge wall | 1 | 1564 × 120 | butts between the cheeks; front face of the cable chase |
| 6 | Lid skirt | 1 | 1560 × 120 | 2 mm clearance each end — it swings past the cheeks |
| 7 | Cheek | 2 | 600 × 120 | full depth; top face at 855 |

1564 = 1600 − 2×18. The skirt is 1560 for running clearance.

Total sheet area used: **2.63 m²**.

### Hardware

| Item | Qty | Spec |
|---|---|---|
| Piano hinge | 1 | 1600 mm stainless, 10 mm knuckle |
| Gas strut | 2 | **Victory 500 mm, 20 kg** — 290 mm compressed, 210 mm stroke, 18 mm body, 8 mm rod, 10 mm ball sockets. Marine Outfitters, $32.99 ea |
| Upper bracket | 2 | 50 mm standoff, 20 mm boss, 10 mm ball stud — lid end |
| Lower bracket | 2 | 20 mm boss × 17 mm off the cheek's inner face, 10 mm ball stud, at x ±765, y 140, z 760 |
| Unistrut channel | 2 | 1370 mm, 41 × 41, 2.5 mm wall |
| Spring nut + M8 | 8 | for the VESA plates |
| VESA plate | 2 | 120 × 120 × 4 steel, slotted 100×100 + 75×75 |
| Lid stop | 2 | **rigid** — folding chest-lid stay locked at 92°, or steel-cored webbing set taut. Not plain nylon (creeps). See §5 |
| Magnetic catch | 2 | holds the lid closed |
| Cable grommet | 2 | 60 mm — one in the lid near the hinge, one in the deck |
| Power strip | 1 | 4 outlet + USB, under the deck |
| Sit/stand frame | 1 | dual motor, 160 cm class — see §6 |

**Buy the 20 kg strut, not the 30 kg.** A gas spring stiffens as it compresses and this one
is 89% compressed when the lid is shut, so the rating you buy is not the force you get. The
20 kg curve is the well-behaved one; the 30 kg would push the lid open on its own. See §5.

## 4. Sheet layout — two 4×8 sheets

**One sheet is impossible.** Every part except the cheeks is ≥1560 mm long, so all six must
run along the 2440 axis. Their widths sum to `600 + 480 + 120 + 120 + 120 + 120 = 1560 mm`
against a 1220 mm sheet. Any two such strips overlap in x (1560 + 1560 > 2440), so all six
cross some common x where they need 1560 mm of width. It cannot fit — this is geometry, not
tight packing.

| | Sheet 1 | Sheet 2 |
|---|---|---|
| Contents | Deck, lid, 2 × cheek | Rear strip, cavity rear, hinge wall, skirt |
| Width used | 1080 + cheeks in the offcut | 480 |
| Utilisation | 63% | 25% |

**Sheet 1:** deck 1600 × 600 and lid 1600 × 480 side by side (1080 of 1220 wide). Both
cheeks come out of the 840 × 1220 offcut at the end.

**Sheet 2:** four 120 mm strips ripped off one edge — rear strip 1600, cavity rear 1564,
hinge wall 1564, skirt 1560. Leaves a 2440 × 740 offcut.

**Cost.** Before this change the design needed three products — 18 mm for the box, 25 mm
for the lid and rear strip, and 2 × 15 mm laminated into the 30 mm deck. That was **three
sheets of three different things**, plus a full-width glue-up for the deck. Now it is **two
sheets of one product** and no lamination. In Canada that is roughly $180–260 for the pair
against $280+ before, depending on grade — and the 2440 × 740 offcut is usable stock.

**Cheaper still, if your supplier cuts:** buy the deck (1600 × 600) and lid (1600 × 480)
pre-cut, and use **one sheet** for the other six parts (30% used). Worth pricing both ways.

### Why 18 mm is enough for the deck

I previously specified 30 mm on the grounds that 18 mm deflects too much across the
1480 mm span between the frame columns. That was wrong — it ignored the crossbeam the
frame already has. Screwed to that crossbeam the span halves:

| Deck | Span | Deflection at 500 N |
|---|---|---|
| 18 mm, no crossbeam | 1480 | 4.3 mm |
| **18 mm, on the crossbeam** | 740 | **0.54 mm** |
| 18 mm, front edge cantilever | 300 | 0.58 mm |

18 mm on the crossbeam is stiffer than 30 mm unsupported. 30 mm was overkill, and the
glue-up was wasted work.

## 5. Mechanism

**Hinge line:** `y = 185`, `z = 878`, parallel to X — 5 mm behind the lid's rear edge and
5 mm above the top face. Continuous piano hinge; it spreads the lid load over 1.6 m, which
three butts cannot. Rout a shallow rebate across the joint so the knuckle sits flush.

### The strut is a stock part

| | |
|---|---|
| Part | **Victory stainless steel gas spring, 500 mm** |
| Supplier | Marine Outfitters (Canada) — also sold as an Osculati-type marine hatch strut |
| Lengths | **290 mm compressed / 500 mm extended**, 210 mm stroke |
| Body / rod | 18 mm tube, 8 mm rod, 10 mm nylon ball sockets, M6 studs |
| Rating | sold in 20 / 30 / 40 kg at the same length, all $32.99 CAD |
| **Buy** | **the 20 kg** (≈196 N) |

**Fit check.** The design needs **313 mm closed → 476 mm open**. That sits inside the
290–500 range with 23 mm of margin at the closed end and 24 mm at the open end, using 163
of the strut's 210 mm of travel. Nothing has to be re-dimensioned to take a real part — the
293 → 476 the mechanism was designed around was within 20 mm of this spring all along.

**Anchors** (right side; mirror for left):

| | Position | Where |
|---|---|---|
| Lower ball | x 765, y 140, z 760 | 20 mm boss, 17 mm long, off the cheek's inner face |
| Upper ball | 350 mm from the lid's rear edge, x ±765 | on a **50 mm standoff** from the lid's underside |

Both ends are now modelled: the lower boss was missing before and the strut was floating
8 mm off the cheek with nothing attaching it.

### Force — buy 20 kg, not 30 kg

A gas spring's force rises as it compresses (F ∝ 1/V), and at closed this strut is **89%
compressed**. So it delivers roughly **1.38× its rated force at closed and 1.04× at open**.
That falloff happens to track the lid's own gravity curve, which is why a modest rating
works. Lid assembly ≈ 29.7 kg, CG 263 mm from the hinge, 76.8 N·m at closed.

| Lid angle | Strut length | Force/strut | Moment arm | Strut torque | Gravity | Net |
|---|---|---|---|---|---|---|
| 0° (closed) | 313 mm | 271 N | 123 mm | 66.7 N·m | 76.8 N·m | −10.1 **closing** |
| 45° | 409 mm | 227 N | 109 mm | 49.6 N·m | 65.8 N·m | −16.3 **closing** |
| 75° | 457 mm | 209 N | 74 mm | 30.9 N·m | 35.5 N·m | −4.6 **closing** |
| 92° (open) | 476 mm | 203 N | 49 mm | 19.9 N·m | 13.5 N·m | +6.4 opening |

The lid stays shut, needs about **3.4 kg of lift at its front edge** through the middle of
the swing, and holds itself open at the top. It will not park at 45° — you raise it all the
way, which is what you want on a desk.

**The 30 kg version would pop the lid open by itself** (+23 N·m at closed, it would not stay
shut at all). Do not fit it first. If the 20 kg proves too weak at full open, the 30 kg is
the same price and swaps in ten minutes — the brackets do not change.

Because the force curve is this well behaved, **the strut does not need to be damped**.

### The stop — mandatory, and it has to be a link

**The struts do not stop the lid. They drive it past 92°** — at the open position they are
still delivering +6.4 N·m in the opening direction.

**And nothing in the geometry catches it.** `inspect.interference` at 100°, 110°, 120° and
130° returns **zero collisions at every angle**. Left to itself the lid keeps rotating until
the strut stalls at about 122°, by which point it is standing out over the back of the desk,
and gravity takes it from there.

So the open angle is defined entirely by the stop you fit, and two things follow:

- **Fit the stop and set it to the design angle**, so the lid rests on the stop and not on
  the struts. Never let the struts hold the open position — they lose pressure and the lid
  creeps further back.
- **Do not use plain nylon webbing.** It carries constant tension from the strut preload
  (about 13 N at the lid's front corner) and creeps; the lid leans back a little more every
  month.

**A local hard stop is not possible on this geometry.** The hinge sits at the extreme rear
edge, so any fixed block next to it works at about 7 mm of leverage — 900 N to hold 6.4 N·m.
A block set far enough back to get real leverage would have to stand 480 mm tall. The stop
has to be a link spanning from the lid to the deck.

| Option | How it works | Verdict |
|---|---|---|
| Folding chest-lid stay | locks rigid at the set angle; trip it to close | **best** — positive, no creep |
| Steel-cored or polyester webbing | taut at 92°, tension only | good — cheap, no tripping |
| Plain nylon webbing | taut at 92° | creeps — avoid |
| Stainless chain | taut at 92° | works, rattles |

Mount at the ends, in the clear width between the monitors and the cheeks — outboard of the
screens, in the plane of the swing, so the link sees the torque and nothing else.

**Fit the struts last.** The lid is unstable until they are on.

**Tip check.** Open, the lid mass sits just past the hinge and the monitors hang forward.
The combined CG stays inside the 600 footprint. The frame's feet are the limiting factor,
not the desk — do not lean hard on the open lid.

## 6. Sit/stand frame

The RELATERA and TROTTEN will not work: RELATERA fits 90/117 cm tops only, TROTTEN's
electric version is sized for 120×70 or 160×80 tops at 50 kg, and its crank version is
680 mm deep against your 600 mm desk.

Specify a **generic dual-motor frame**, 160 cm class:

| Requirement | Target | Why |
|---|---|---|
| Width range | 1100–1600 adjustable | must reach exactly 1600 |
| Foot depth | **≤ 600 mm** | your desk is 600 deep; most frames are 600–700 |
| Height range | top at 620–1100+ | 717 needed for sitting; ~1080 for standing |
| Load rating | **≥ 100 kg** | flip assembly is ~30 kg at the rear |
| Mounting | flat top plate, screws up into the deck | deck is 18 mm — use 12 mm screws |
| Crossbeam | one running the length | this is what makes an 18 mm deck work |

Check the foot depth before you buy — a 700 mm foot on a 600 mm desk will stick out the back.

## 7. Cable routing

Monitor power + DP/HDMI run along the unistrut rails to one end, through a 60 mm grommet in
the lid ~100 mm from the hinge, then into the **rear cable chase** (the void between the
cavity rear wall and the hinge wall, 1564 × 84 × 120), and down through a deck grommet.

Leave a **300 mm service loop**. The cable is carried at the hinge line so it barely changes
length through the swing. Route it inboard of the strut or the strut will chew it.

## 8. Build order

1. Rip sheet 2 into four 120 mm strips; crosscut the rear strip, cavity rear, hinge wall
   and skirt. Cut the deck, lid and cheeks from sheet 1.
2. Build the top box on the deck: cavity rear wall, both cheeks, hinge wall, rear strip.
   The internal walls and skirt butt **between** the cheeks — nothing overlaps at the
   corners. All top faces must land on 855 ± 0.5 mm; that is the plane the lid closes onto.
3. Build the lid flat: lid panel, skirt, unistrut rails, VESA plates. Check it is flat before
   it goes near the frame.
4. Fit the piano hinge. Hang it, swing by hand, confirm the skirt misses the cheeks
   (2 mm each side) and the lid's rear corner clears the rear strip through the whole arc.
5. Fit the lid stops and set them at 92°. **Push down hard on the open lid and confirm it
   cannot go past 93°** — the struts will happily drive it to 122° if you let them.
6. Mount the deck on the sit/stand frame. Check the frame at both height extremes with the
   lid closed — the lid must clear the wall behind it through the full range.
7. **Fit struts last.** Two people. Lower the balls, then the standoff brackets, then ease
   the struts on.
8. Mount monitors, set heights on the rails, cable up, test the full swing with cables
   attached before final tie-downs.
9. Finish: oak veneer on the lid top face, solid oak lipping on exposed ply edges, hardwax
   oil. Veneer **after** the hinge is fitted or the hinge line telegraphs through.

## 9. Open questions

- Frame model — have you picked one? Send me the foot depth and I will check it against 600.
- Sheet goods: MDF-core veneer ply (flattest under veneer, cheapest) or birch throughout?
- Do you want the power strip switched from the front edge?
- Shall I generate the DXF nest + ShopBot `.sbp` in your cabinet-v2 style? Note the bed is
  1220 × 1220, so the 1560–1600 parts still need tiling even at 18 mm.

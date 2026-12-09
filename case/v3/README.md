# Case v3: no separate mount plate

Same as [v2](../v2/README.md), but the mount plate is merged into the last part. B2 is a solid 10 mm block
with a blind pocket for the battery holder and a 1 mm back wall. It stays on the fridge, and the case
opens between B1 and B2.

**Size: 90.5 × 45 × 30.7 mm** (v2: 33.2 mm deep), 3 parts instead of 4.

![v3 on a fridge](out/render_v3_fridge.png)

![Side sections](out/sections_v3.png)

| Part | Blank | What's in it |
|---|---|---|
| A, front | 10.2 mm | **Same as v2**: window and board pocket |
| B1, ring | 10 mm | Cavity cut through; 4 magnets and 2 pin holes in its **back** face |
| B2, back block | 10.5 mm | All milled from the front, back face untouched: holder pocket 9.5 mm deep (1 mm back wall), 2 dowel pins, and four 9.5 mm magnet pockets, each with a stack of 3 magnets resting on the bottom, 1 mm from the fridge and 0.5 mm below B2's front |

- **A and B1 are glued together.** Pull them off B2 to swap the battery: the holder sits on A's shoulders
  and lifts out with them.
- **B2 stays on the fridge.** Its back face is plain wood. The magnet stacks hold through 1 mm of it: a
  stack of three acts like one Ø8 × 9 mm magnet, roughly 2–3 kg in total through the wood (an estimate;
  test it on your fridge first). The case weighs about 130 g.
- The cavity is 10 + 9.5 = **19.5 mm** for a 19 mm holder: 0.5 mm to spare, enough for a thin felt or
  foam pad on top of the holder. The script warns if the cavity is too shallow.

## Parts to buy (differences from v2)

- **16 magnets** Ø8 × 3 mm instead of 8: one per corner in B1, a stack of three per corner in B2. A 3 mm
  steel disc can replace the middle magnet of each stack, at some loss of force.
- No 3 mm plywood.
- Two Ø3 dowels about 7 mm long: glued 4 mm into B2, sticking out 3 mm into B1.

## Files

```sh
python3 case_v3.py       # drawings (SVG/PNG) and DXF per face in out/
python3 gcode_v3.py      # G-code in out/gcode/
python3 cad_v3.py        # STEP models in out/cad/ (needs: pip install cadquery)
python3 render_v3.py     # renders (needs: pip install bpy)
python3 draw_sections_v3.py   # dimensioned side sections: out/sections_v3.png
```

`out/cad/` has `part_A.step`, `part_B1.step`, `part_B2.step` and `assembly_v3.step` (B2's back on Z = 0,
front of A on top, dowels included). Holes and dog-bones are true cylinders, so they measure properly in
Fusion or FreeCAD.

Change `stock_b`, `stock_c` or `back_wall` if your blanks measure differently.

## Milling

For every file: **X0 Y0 = lower-left corner of the face that's up, Z0 = top of that face.** Run at about
5,000–6,000 rpm. Each file pauses at `M0` before cutting so you can start the spindle.

**B1** (back face up, taped to a backer board): the same toolpaths as v2's B2.

| # | File | Tool |
|---|---|---|
| 1 | `B1_1_back_magnets.nc` | 3.175 mm end mill |
| 2 | `B1_2_back_pins.nc` | 3 mm drill, re-zero Z |
| 3 | `B1_3_back_cavity.nc` | 3.175 mm end mill, re-zero Z; through-cut with 4 tabs |

**B2** (front face up, one setup; taped to a flat backer so the 1 mm floors are supported):

| # | File | Tool |
|---|---|---|
| 1 | `B2_1_front_magnets.nc` | 3.175 mm end mill; four pockets 9.5 mm deep |
| 2 | `B2_2_front_pins.nc` | 3 mm drill, re-zero Z |
| 3 | `B2_3_front_holder_pocket.nc` | 3.175 mm end mill, re-zero Z; ~80 min |

- The magnet pockets and the holder pocket are both 9.5 mm deep, with 1.2 mm of wood between them. Clear
  chips often and go gently on the last levels; the glued-in magnets stiffen that wall afterwards.
- Push each stack to the bottom of its pocket before the glue sets: the magnets should sit 1 mm from
  the fridge and 0.5 mm below B2's front. The B1 magnets still pull through that small gap.
- A's files are the same as v2; part A is already made.

## Assembly

1. **Magnets:** stack four magnets per corner into a column and mark the top of each column. Keep that
   order and direction through the case, with the marked side towards the front (towards A):
   - top magnet → B1's back face,
   - the other three, as a stack → the B2 pocket.

   Then B1 and B2 pull together. Glue B1's magnet flush with its face, and each B2 stack at the bottom of
   its pocket, with epoxy.
2. **Pins:** glue the dowels into B2's front face, 3 mm sticking out. Sand them slightly if B1 is tight.
3. **Glue A to B1** with wood glue, edges flush, as in v2. Don't glue B1 to B2.
4. **Electronics:** board in A's pocket with ~7 mm foam behind it, holder on A's shoulders, cell in. Press
   A + B1 onto B2.

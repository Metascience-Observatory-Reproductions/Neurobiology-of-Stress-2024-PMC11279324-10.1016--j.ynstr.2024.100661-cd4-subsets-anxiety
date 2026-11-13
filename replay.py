"""Regenerate 72 cells of the supplementary spreadsheet mmc4.xls (sheet "Sheet1") of
Dai et al., Neurobiology of Stress 2024, from NumPy's legacy generator with seed 42, and compare
them with the published values (mmc4_sheet1.csv).

The 18 rows involved are, in stream order: HC11, HC12 ... HC26, HC10, HC28.
  TIGIT+PD1-Treg  = round(normal(54.93, 9.76), 2)       normal draws 14..31 of the stream
  TIGIT-PD1+Treg  = round(uniform(0.44, 1.84), 2)       the next 18 uniforms of the same stream
  TIGIT+PD1+Treg  = round(uniform(1.76, 4.34), 2)       18 uniforms from a fresh stream, seed 42
  TIGIT-PD1-Treg  = 100 - the other three columns                      (derived)
For the two uniform columns the first and last of the 18 positions (HC11 and HC28) hold the range
bounds themselves instead of the draw.

Writes compare.csv (published, generated, diff for every cell) and exits non-zero on any mismatch.
Needs only NumPy.
"""
import csv
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
IDS = [f"HC{i}" for i in range(11, 27)] + ["HC10", "HC28"]     # stream order
COLS = ["TIGIT+PD1-Treg", "TIGIT+PD1+Treg", "TIGIT-PD1+Treg", "TIGIT-PD1-Treg"]
N = len(IDS)

# --- the recipe --------------------------------------------------------------------------
# One stream, seed 42: 32 normals (the last 18 are used), then, continuing the same stream,
# 18 uniforms. A fresh stream with the same seed gives the other uniform column.
rs = np.random.RandomState(42)                      # np.random.seed(42)
gen_a = rs.normal(54.93, 9.76, 32)[14:]             # TIGIT+PD1-Treg
gen_c = rs.uniform(0.44, 1.84, N)                   # TIGIT-PD1+Treg (stream doubles 40..57)
gen_c[0], gen_c[-1] = 0.44, 1.84                    # the first and last positions hold the bounds
rs = np.random.RandomState(42)                      # np.random.seed(42) again
gen_b = rs.uniform(1.76, 4.34, N)                   # TIGIT+PD1+Treg (stream doubles 0..17)
gen_b[0], gen_b[-1] = 1.76, 4.34

# D: derived from the three rounded columns
r2 = lambda x: np.round(x, 2)
gen_d = 100 - r2(gen_a) - r2(gen_b) - r2(gen_c)
GEN = dict(zip(COLS, (gen_a, gen_b, gen_c, gen_d)))
BOUND = {"TIGIT+PD1+Treg": (0, N - 1), "TIGIT-PD1+Treg": (0, N - 1)}     # cells holding a bound

# --- compare -----------------------------------------------------------------------------
sheet = {r["ID"]: r for r in csv.DictReader(open(HERE / "mmc4_sheet1.csv", encoding="utf-8"))}
all_ids = list(sheet)
header = ["ID", "sheet_row", "stream_index"] + [f"{c}_{k}" for c in COLS for k in ("published", "generated", "diff")]
out, ok = [], {"draw": 0, "bound": 0, "derived": 0}
need = {"draw": 0, "bound": 0, "derived": 0}
for i, rid in enumerate(IDS):
    row = {"ID": rid, "sheet_row": all_ids.index(rid) + 2, "stream_index": i}
    for c in COLS:
        pub, gen = float(sheet[rid][c]), float(GEN[c][i])
        kind = "derived" if c == COLS[3] else ("bound" if i in BOUND.get(c, ()) else "draw")
        good = abs(pub - gen) < 1e-9 if kind == "derived" else abs(pub - round(gen, 2)) < 1e-9
        need[kind] += 1
        ok[kind] += good
        d = pub - gen
        row[f"{c}_published"] = repr(pub)
        row[f"{c}_generated"] = repr(gen)
        row[f"{c}_diff"] = "0" if d == 0 else f"{d:.2e}"
    out.append(row)
with open(HERE / "compare.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, header)
    w.writeheader()
    w.writerows(out)

print(f"drawn cells (3 columns, round to 2 decimals): {ok['draw']} of {need['draw']} reproduced")
print(f"range-bound cells (HC11 and HC28 in the two uniform columns): {ok['bound']} of {need['bound']} equal the bounds")
print(f"derived cells (TIGIT-PD1-Treg = 100 - the other three, to 1e-9): {ok['derived']} of {need['derived']} reproduced")
tot, n = sum(ok.values()), sum(need.values())
print(f"{tot} of {n} cells reproduced ({ok['draw']} drawn, {ok['bound']} range bounds, {ok['derived']} derived).")
sys.exit(0 if tot == n else 1)

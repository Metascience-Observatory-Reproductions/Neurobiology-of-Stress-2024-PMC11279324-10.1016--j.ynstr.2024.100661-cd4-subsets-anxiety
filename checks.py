"""Consistency checks on the supplementary spreadsheet mmc4.xls that need no generator, plus
the generator-based checks that replay.py does not print.

 1. Which rows were edited: rows whose four TIGIT-Treg percentages sum to exactly 100.
 2. Cells stored with long decimals (computed cells), by row.
 3. The uniform range, fitted from the draws alone, against the HC11 and HC28 values.
 4. Stream bookkeeping: 32 normals use 40 doubles; the third column starts there.
 5. HC27, the one row inside the block that is not part of the stream.
 6. Column statistics of the stream rows against the rest of each column.
 7. Table 2 of the paper recomputed from the spreadsheet (medians, quartiles, means).

Run:  python checks.py      (NumPy only; SciPy is not needed)
"""
import csv
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
rows = list(csv.DictReader(open(HERE / "mmc4_sheet1.csv", encoding="utf-8")))
ids = [r["ID"] for r in rows]
col = lambda c: np.array([float(r[c]) for r in rows])
T = ["TIGIT+PD1-Treg", "TIGIT+PD1+Treg", "TIGIT-PD1+Treg", "TIGIT-PD1-Treg"]
STREAM_IDS = [f"HC{i}" for i in range(11, 27)] + ["HC10", "HC28"]
ix = [ids.index(i) for i in STREAM_IDS]

print(f"0. The sheet: {len(rows)} rows ({sum(i.startswith('AD') for i in ids)} AD, "
      f"{sum(i.startswith('HC') for i in ids)} HC), {len(rows[0]) - 1} data columns.")

# 1 ----------------------------------------------------------------------------------------
print("\n1. TIGIT-Treg percentages: rows where the four columns sum to 100 (within 1e-9)")
tot = sum(col(c) for c in T)
exact = [i for i, t in zip(ids, tot) if abs(t - 100) < 1e-9]
print("   rows:", ", ".join(exact))
hc_exact = [i for i in exact if i.startswith("HC")]
print(f"   {len(hc_exact)} HC rows: HC10-HC26 and HC28 = the 18 stream rows: "
      f"{sorted(hc_exact, key=lambda s: int(s[2:])) == sorted(STREAM_IDS, key=lambda s: int(s[2:]))}")
print("   HC27 sums to", round(float(tot[ids.index('HC27')]), 2), "; the other HC rows (HC1-HC9) sum to",
      f"{min(tot[28:37]):.2f}-{max(tot[28:37]):.2f}", "; AD rows that sum to 100 exactly:",
      [i for i in exact if i.startswith("AD")])
print("   Outside the stream rows the sums scatter around 100 by up to",
      f"{max(abs(t - 100) for i, t in zip(ids, tot) if i not in exact):.2f}, as expected from 3-significant-digit rounding.")

# 2 ----------------------------------------------------------------------------------------
print("\n2. Cells stored with 8 or more decimals (computed cells), by row")
longcells = {}
for r in rows:
    for c, v in r.items():
        if c != "ID":
            dec = len(v.split(".")[1]) if "." in v else 0
            if dec >= 8:
                longcells.setdefault(r["ID"], []).append(c)
print("   rows with at least one such cell:", ", ".join(longcells))
print("   HC rows without any:", [i for i in ids if i.startswith("HC") and i not in longcells])
print("   AD rows with any:", [i for i in longcells if i.startswith("AD")])
n_d = sum(len(rows[ids.index(i)]["TIGIT-PD1-Treg"].split(".")[1]) >= 12 for i in STREAM_IDS)
print(f"   TIGIT-PD1-Treg is stored with float noise (>= 12 decimals) in {n_d} of the 18 stream rows;")
n_o = sum(len(rows[ids.index(i)][x].split(".")[1]) >= 12 if "." in rows[ids.index(i)][x] else 0 for i in STREAM_IDS for x in T[:3])
print(f"   the other 3 columns of that group: {n_o} such cells in the 18 rows.")
for cell in ("Th", "Treg"):
    g = [f"KLRG1{a}CD57{b}{cell}" for a, b in (("+", "+"), ("+", "-"), ("-", "+"), ("-", "-"))]
    s100 = [abs(sum(float(r[x]) for x in g) - 100) < 1e-6 for r in rows if r["ID"] in longcells]
    print(f"   KLRG1 {cell} group sums to 100 (within 1e-6) in {sum(s100)} of the {len(s100)} rows with long cells")
cols_long = sorted({c for v in longcells.values() for c in v})
print(f"   columns with such cells ({len(cols_long)}):", ", ".join(cols_long))

# 3 ----------------------------------------------------------------------------------------
print("\n3. Uniform bounds fitted from the drawn cells alone vs the values at HC11 and HC28")
RS = np.random.RandomState(42)
u_b = RS.random_sample(18)
u_c = np.random.RandomState(42).random_sample(58)[40:]
for name, u in (("TIGIT+PD1+Treg", u_b), ("TIGIT-PD1+Treg", u_c)):
    c = col(name)
    sel = [k for k in range(1, 17)]                            # stream positions 1..16 are drawn cells
    y = np.array([c[ix[k]] for k in sel])
    A = np.vstack([np.ones(16), u[1:17]]).T
    (a, b), *_ = np.linalg.lstsq(A, y, rcond=None)
    lo, hi = c[ix[0]], c[ix[17]]
    print(f"   {name}: fitted lower bound {a:.4f}, upper bound {a + b:.4f}; published HC11 = {lo}, HC28 = {hi}; "
          f"rounded fit equals them: {round(a, 2) == lo and round(a + b, 2) == hi}")
    print(f"      draws at the two bound positions would give {a + b * u[0]:.2f} (HC11) and {a + b * u[17]:.2f} (HC28)")

# 4 ----------------------------------------------------------------------------------------
print("\n4. Stream bookkeeping")
rs = np.random.RandomState(42)
rs.standard_normal(32)
nxt = rs.random_sample(1)[0]
u = np.random.RandomState(42).random_sample(80)
print(f"   after 32 standard normals the next uniform is double number {int(np.argmin(abs(u - nxt)))} of the stream")
print("   (the polar method uses a variable number of doubles per pair of normals)")
first14 = np.round(54.93 + 9.76 * np.random.RandomState(42).standard_normal(14), 2)
print("   normal(54.93, 9.76) draws 0..13:", first14.tolist())
print("   any of them present in the TIGIT+PD1-Treg column:", bool(np.isin(first14, col("TIGIT+PD1-Treg")).any()))

# 5 ----------------------------------------------------------------------------------------
print("\n5. HC27 (between HC26 and HC28, outside the stream rows)")
h = ids.index("HC27")
print("   TIGIT-Treg columns:", {c: float(rows[h][c]) for c in T}, "; they sum to", round(float(tot[h]), 2))
print("   One row cannot be tested against a generator, so HC27 is not claimed either way.")

# 6 ----------------------------------------------------------------------------------------
print("\n6. Column statistics, drawn rows vs the rest of the column")
for c in T[:3]:
    x = col(c)
    d = np.array([x[k] for k in ix])
    rest = np.delete(x, ix)
    print(f"   {c}: stream rows mean {d.mean():.2f} sd {d.std(ddof=1):.2f}; the other 38 rows mean {rest.mean():.2f} sd {rest.std(ddof=1):.2f}")

# 7 ----------------------------------------------------------------------------------------
print("\n7. Table 2 recomputed from the spreadsheet (SPSS-style quartiles; sheet 'AD' vs 'HC' rows)")
ad = np.array([i.startswith("AD") for i in ids])
T2 = [  # sheet column, factor, kind, printed AD, printed HC
    ("Tcells", 100, "med", (75.3, 70.3, 81.2), (64.1, 58.1, 75.4)),
    ("CD4T", 100, "mean", (55.22, 2.31), (48.98, 1.75)),
    ("CD27+CD45RA+Th", 1, "med", (34.9, 21.1, 43.9), (48.2, 41.4, 54.0)),
    ("CD27+CD45RA-Th", 1, "mean", (41.34, 2.64), (27.41, 1.63)),
    ("CD27CD28Th", 1, "med", (66.0, 58.3, 73.4), (83.3, 77.8, 88.1)),
    ("CD27CD28Th_A", 1, "med", (1.15, 0.67, 2.36), (0.60, 0.27, 1.05)),
    ("CD27CD28Th_B", 1, "med", (27.1, 20.1, 36.6), (14.2, 9.49, 17.2)),
    ("CD27CD28Th_C", 1, "med", (4.04, 1.67, 8.28), (1.95, 1.15, 2.94)),
    ("CD27+CD45RA-Treg", 1, "mean", (58.34, 2.97), (46.94, 2.10)),
    ("CD27CD45RATreg_C", 1, "mean", (16.86, 2.18), (23.66, 1.66)),
    ("CD27CD28Treg", 1, "med", (35.1, 23.9, 49.1), (78.9, 74.3, 80.8)),
    ("CD27CD28Treg_A", 1, "med", (35.5, 9.63, 48.4), (0.245, 0.105, 0.35)),
    ("CD27CD28Treg_C", 1, "med", (5.64, 2.73, 9.67), (1.74, 0.675, 7.05)),
]
close = lambda a, b: abs(a - b) <= max(0.005 * abs(b), 0.006)
med_ok = q_ok = q_n = mean_ok = mean_n = med_n = 0
for name, f, kind, pa, ph in T2:
    x = col(name) * f
    for grp, printed in (("AD", pa), ("HC", ph)):
        v = x[ad] if grp == "AD" else x[~ad]
        if kind == "med":
            m, q1, q3 = np.percentile(v, [50, 25, 75], method="weibull")
            med_n += 1; q_n += 2
            med_ok += close(m, printed[0])
            q_ok += close(q1, printed[1]) + close(q3, printed[2])
            tag = f"median {m:.3g} ({q1:.3g}, {q3:.3g}) vs printed {printed[0]} ({printed[1]}, {printed[2]})"
        else:
            m, se = v.mean(), v.std(ddof=1) / np.sqrt(len(v))
            mean_n += 1
            mean_ok += close(m, printed[0]) and close(se, printed[1])
            tag = f"mean {m:.2f} +- {se:.2f} (SE) vs printed {printed[0]} +- {printed[1]}"
        print(f"   {name:<17}{grp}: {tag}")
print(f"   medians equal to the printed ones: {med_ok} of {med_n}; quartiles equal: {q_ok} of {q_n}; "
      f"mean and SE equal: {mean_ok} of {mean_n}.")
print("   (The TIGIT columns are not in Table 2: the paper reports no TIGIT/PD-1 Treg difference.)")

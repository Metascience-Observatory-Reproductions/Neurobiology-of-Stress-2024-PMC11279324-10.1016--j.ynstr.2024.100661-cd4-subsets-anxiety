# Reproducing data in "CD4⁺ T-cell subsets are associated with chronic stress effects in newly diagnosed anxiety disorders" with a random number generator

**Summary**

- 72 cells of the supplementary spreadsheet `mmc4.xls` (Sheet1, healthy-control rows HC10 to HC26 and HC28) are reproduced: 50 values drawn from NumPy's legacy generator with seed 42, 4 cells that equal the bounds of one of the draws' ranges, and 18 cells computed from them.
- The columns are three Treg subset percentages (TIGIT+PD1-, TIGIT+PD1+ and TIGIT-PD1+) and the fourth column of that group, TIGIT-PD1-Treg, which equals 100 minus the other three.
- The sheet holds per-participant flow-cytometry percentages. The paper never says any of them were simulated, and says the data "will be made available on request".
- The 18 rows form one block: they are the only healthy-control rows whose four TIGIT-Treg percentages sum to exactly 100, and the 16 draws behind the uniform columns let the bounds be fitted independently, which gives the published HC11 and HC28 values.

## Paper

Dai B., Li T., Cao J., Zhao X., Jiang Y., Shi L., Wei J. "CD4⁺ T-cell subsets are associated with chronic stress effects in newly diagnosed anxiety disorders." *Neurobiology of Stress* 2024; 31: 100661. [doi:10.1016/j.ynstr.2024.100661](https://doi.org/10.1016/j.ynstr.2024.100661) · [Europe PMC](https://europepmc.org/article/PMC/PMC11279324).

## Important

Findings discussed in this README file are presented for informational purposes only. Nothing shown or expressed is intended to be an accusation of misconduct against any party, nor should be used in place of an independent investigation by responsible authorities. We believe the material included here is accurate; however, this material has not been independently verified, audited, or tested. We cannot and do not guarantee that it is error-free. Everything here is based on publicly available information, which may be incomplete or in error. Additional information, such as raw data or clarification by the authors, could affect the information presented and any concerns expressed. So far as we know, none of the authors involved in the production of this material have any financial conflicts of interest with the research or researchers discussed.

## Dataset

`mmc4.xls` ("Multimedia component 4") has one sheet: 56 rows, AD1 to AD28 (anxiety patients) and HC1 to HC28 (healthy controls), and 50 columns of CD4⁺ T-cell subset percentages, named as in the file (`TIGIT+PD1-Treg`, `CD38+HLADR+Th`, and so on). `mmc4_sheet1.csv` is the sheet transcribed with every value kept as stored. The paper does not say which supplementary file is which. The nearest description is in Results, section 3.2: "identify 44 different CD4+T cell subsets" (Supplementary Table 2).

What the paper says about the participants and the measurements:

- Methods, section 2.1: "In total, 28 patients with generalized anxiety disorder or panic disorder and 28 matched with age and sex for healthy individuals were enrolled from Peking Union Medical College Hospital between August and December 2022."
- Section 2.3: "Multiparametric flow cytometry panels were developed and validated to characterize CD4+ T-cell subsets." The Introduction lists the exhaustion markers as "(PD1, TIGIT)".
- Data availability: "Data will be made available on request."

The TIGIT and PD-1 Treg subsets are not in Table 2, which lists the 13 subsets that differed between the groups.

## Finding

The 18 rows, taken in the order HC11, HC12 to HC26, HC10, HC28, hold these draws of NumPy's legacy generator (`np.random.seed`, i.e. `RandomState`):

```python
import numpy as np

np.random.seed(42)
a = np.random.normal(54.93, 9.76, 32)[14:]    # TIGIT+PD1-Treg      (18 values)
c = np.random.uniform(0.44, 1.84, 18)         # TIGIT-PD1+Treg      (next 18 numbers of the same stream)
np.random.seed(42)
b = np.random.uniform(1.76, 4.34, 18)         # TIGIT+PD1+Treg      (fresh stream, same seed)
b[0], b[-1] = 1.76, 4.34                      # the first and last position hold the bounds
c[0], c[-1] = 0.44, 1.84
d = 100 - a - b - c                           # TIGIT-PD1-Treg, from the rounded values
# a, b, c are rounded to 2 decimals
```

- **Drawn cells: 50 of 50.** TIGIT+PD1-Treg 18 of 18, TIGIT+PD1+Treg 16 of 16, TIGIT-PD1+Treg 16 of 16, all equal to the draw rounded to 2 decimals.
- **Bound cells: 4 of 4.** At HC11 and HC28 the two uniform columns hold the range bounds (1.76 and 4.34; 0.44 and 1.84), not the draw there. `replay.py` takes these bounds as inputs. The independent evidence is check 3 below.
- **Derived cells: 18 of 18.** TIGIT-PD1-Treg equals 100 minus the other three columns to within 1e-9. The stored values carry floating-point noise (for example 59.70999999999999) in 11 of the 18 rows.
- **Distributions.** Normal with mean 54.93 and SD 9.76, and two uniforms.
- **Stream positions.** Normal draws 14 to 31 (draws 0 to 13 appear nowhere in the sheet's TIGIT+PD1-Treg column). After 32 normals the stream has used 40 of its doubles, and TIGIT-PD1+Treg occupies doubles 40 to 57. TIGIT+PD1+Treg occupies doubles 0 to 17 of a stream seeded again. The last two positions of each block are HC10 and HC28.
- The paper does not say these values were simulated, drawn or imputed.

Run `python replay.py` (NumPy only). It rewrites `compare.csv` and exits non-zero on any mismatch:

    drawn cells (3 columns, round to 2 decimals): 50 of 50 reproduced
    range-bound cells (HC11 and HC28 in the two uniform columns): 4 of 4 equal the bounds
    derived cells (TIGIT-PD1-Treg = 100 - the other three, to 1e-9): 18 of 18 reproduced
    72 of 72 cells reproduced (50 drawn, 4 range bounds, 18 derived).

## Published vs generated values

All 18 rows, in stream order, with the generated value rounded as printed (built from `compare.csv`, which holds the exact generator output and the difference for every cell):

<table>
<tr><th rowspan="2">Sheet row</th><th rowspan="2">ID</th><th colspan="2">TIGIT+PD1-Treg</th><th colspan="2">TIGIT+PD1+Treg</th><th colspan="2">TIGIT-PD1+Treg</th><th colspan="2">TIGIT-PD1-Treg</th></tr>
<tr><th>published</th><th>generated</th><th>published</th><th>generated</th><th>published</th><th>generated</th><th>published</th><th>generated</th></tr>
<tr><td>40</td><td>HC11</td><td>38.09</td><td>38.09</td><td>1.76</td><td>1.76</td><td>0.44</td><td>0.44</td><td>59.71</td><td>59.71</td></tr>
<tr><td>41</td><td>HC12</td><td>49.44</td><td>49.44</td><td>4.21</td><td>4.21</td><td>1.13</td><td>1.13</td><td>45.22</td><td>45.22</td></tr>
<tr><td>42</td><td>HC13</td><td>45.04</td><td>45.04</td><td>3.65</td><td>3.65</td><td>0.49</td><td>0.49</td><td>50.82</td><td>50.82</td></tr>
<tr><td>43</td><td>HC14</td><td>58.00</td><td>58.00</td><td>3.30</td><td>3.30</td><td>1.71</td><td>1.71</td><td>36.99</td><td>36.99</td></tr>
<tr><td>44</td><td>HC15</td><td>46.07</td><td>46.07</td><td>2.16</td><td>2.16</td><td>0.80</td><td>0.80</td><td>50.97</td><td>50.97</td></tr>
<tr><td>45</td><td>HC16</td><td>41.15</td><td>41.15</td><td>2.16</td><td>2.16</td><td>1.37</td><td>1.37</td><td>55.32</td><td>55.32</td></tr>
<tr><td>46</td><td>HC17</td><td>69.23</td><td>69.23</td><td>1.91</td><td>1.91</td><td>0.88</td><td>0.88</td><td>27.98</td><td>27.98</td></tr>
<tr><td>47</td><td>HC18</td><td>52.73</td><td>52.73</td><td>3.99</td><td>3.99</td><td>1.17</td><td>1.17</td><td>42.11</td><td>42.11</td></tr>
<tr><td>48</td><td>HC19</td><td>55.59</td><td>55.59</td><td>3.31</td><td>3.31</td><td>1.21</td><td>1.21</td><td>39.89</td><td>39.89</td></tr>
<tr><td>49</td><td>HC20</td><td>41.02</td><td>41.02</td><td>3.59</td><td>3.59</td><td>0.70</td><td>0.70</td><td>54.69</td><td>54.69</td></tr>
<tr><td>50</td><td>HC21</td><td>49.62</td><td>49.62</td><td>1.81</td><td>1.81</td><td>1.80</td><td>1.80</td><td>46.77</td><td>46.77</td></tr>
<tr><td>51</td><td>HC22</td><td>56.01</td><td>56.01</td><td>4.26</td><td>4.26</td><td>1.53</td><td>1.53</td><td>38.20</td><td>38.20</td></tr>
<tr><td>52</td><td>HC23</td><td>43.70</td><td>43.70</td><td>3.91</td><td>3.91</td><td>1.76</td><td>1.76</td><td>50.63</td><td>50.63</td></tr>
<tr><td>53</td><td>HC24</td><td>58.60</td><td>58.60</td><td>2.31</td><td>2.31</td><td>1.69</td><td>1.69</td><td>37.40</td><td>37.40</td></tr>
<tr><td>54</td><td>HC25</td><td>49.07</td><td>49.07</td><td>2.23</td><td>2.23</td><td>1.28</td><td>1.28</td><td>47.42</td><td>47.42</td></tr>
<tr><td>55</td><td>HC26</td><td>52.08</td><td>52.08</td><td>2.23</td><td>2.23</td><td>1.73</td><td>1.73</td><td>43.96</td><td>43.96</td></tr>
<tr><td>39</td><td>HC10</td><td>49.06</td><td>49.06</td><td>2.54</td><td>2.54</td><td>0.56</td><td>0.56</td><td>47.84</td><td>47.84</td></tr>
<tr><td>57</td><td>HC28</td><td>73.01</td><td>73.01</td><td>4.34</td><td>4.34</td><td>1.84</td><td>1.84</td><td>20.81</td><td>20.81</td></tr>
</table>

## Supporting observations (`python checks.py`)

1. **The 18 rows are a block.** Among the HC rows, HC10 to HC26 and HC28 are exactly those whose four TIGIT-Treg percentages sum to 100 within 1e-9. HC27 sums to 99.98 and HC1 to HC9 to 99.92 to 100.04. Four AD rows (AD1, AD2, AD5, AD21) also sum to 100.
2. **Other computed-looking cells.** 19 columns hold cells stored with 8 or more decimals, such as `KLRG1+CD57+Th` and `CD27CD28Th` (the KLRG1 groups sum to 100 within 1e-6 in those rows). They occur in the 18 rows and also in AD1 and AD2, so they do not mark the block alone.
3. **Bounds fitted from the draws alone.** A least-squares fit of the 16 drawn values of each uniform column on the generator's draws gives bounds 1.7585 and 4.3389 (TIGIT+PD1+Treg) and 0.4401 and 1.8415 (TIGIT-PD1+Treg). Rounded, these equal the published HC11 and HC28 values in 4 of 4 cases. The draws at those two positions would have given 2.72 and 3.11, and 0.61 and 0.71.
4. **The block is narrower than the rest of its columns.** SDs in the 18 rows against the other 38: 9.26 vs 14.83 (TIGIT+PD1-Treg), 0.94 vs 3.19 (TIGIT+PD1+Treg), 0.49 vs 1.37 (TIGIT-PD1+Treg).
5. **The sheet and Table 2 differ slightly.** Recomputing Table 2's rows from the sheet gives the printed median in 14 of 18 cases, the printed quartiles in 5 of 36, and the printed mean and SE in 0 of 8 (quartiles by the SPSS convention, SEs). Differences are small, for example CD4+ T cells in AD: mean 55.73 with SE 2.21 in the sheet against 55.22 ± 2.31 printed. The TIGIT columns are not in Table 2, so the generated cells do not enter it.

## Not explained

- **The other columns of the same 18 rows.** Eight KLRG1 columns, the TIGIT Th, CD38 Th and CD38 Treg columns, and the CD27/CD28 columns at HC10 and HC28 are 2-decimal or normalised numbers. A screen of the 18 rows in stream order (`screen/mmc4_stream_order.screen.json`) finds only the three columns above. A search for 2-decimal values behind the normalised KLRG1 cells (`screen/klrg1_raw.csv`, found by search and so not unique) finds no generator match (`screen/klrg1_raw.screen.json`). Whether they come from another procedure is not known.
- **HC27.** It lies inside the block (HC11 to HC28) but is not in the stream: one row cannot be tested.
- **Draws 0 to 13** of the normal stream, and where 54.93, 9.76, and the bounds 1.76, 4.34, 0.44, 1.84 come from, are unknown.
- **Which rows of Table 2 come from this sheet.** See observation 5.
- **Rows HC10 and HC28 last.** Why the two rows sit at the end of the stream order is not known.

## Open checks

- `mmc1`, `mmc2`, `mmc3`, `mmc5` and the PDF's Supplementary Table 2 were not examined; the first three may hold the same data or its source.
- Compare against the underlying flow-cytometry (FlowJo) exports, which the paper says "will be made available on request".

## Technical notes

- The legacy `RandomState` normal is the polar method, which uses a variable number of 53-bit doubles per pair of values; 32 normals from seed 42 use 40 doubles, which is where `c` starts (`checks.py`, check 4).
- The generator-details table below lists only the blocks the screen matched (16, 15 and 15 values, 46 in all). This write-up extends them to the full block: HC10 and HC28 for the normal column (draws 30 and 31) and HC10 for the uniform columns, plus the two bounds and the derived column.
- `replay.m` and the other kit files are the kit's own, for those 46 values. The normal draws have no MATLAB equivalent here (MATLAB's `randn` is a different algorithm), so the repository's own replay is `replay.py`.

## Status

- Found with `rngdetect` version 0.1.0 (PMC Open Access supplementary-spreadsheet screen, 2026-11-13).
- Reviewer verdict: *pending*.
- The authors and the journal have not been contacted.
- The repository documents a reproducible numerical match and does not establish how or why the values entered the paper.

## About this reproduction

This repository documents one paper. A short script reproduces values that the paper
presents as data or results exactly from a standard random-number generator with a well-known
seed. The scripts are self-contained (NumPy, and MATLAB/GNU Octave or R where the authors
probably used that language), so you do not need to trust any detection tool: run them and
compare the output with the published values.

The match was replayed independently and reviewed against the paper's text. The scripts and
this write-up were prepared with AI assistance (Claude Sonnet 5.5); `replay.py` fails unless every
cell it reports as reproduced equals the published value, and any published cell that does not
reproduce is listed under "Not explained".

**Reading it.** A reproduced column shows that the published numbers equal a generator's
output. It does not show how they got there. There can be innocent explanations, such as a
placeholder table left in by mistake, a disclosed simulation we missed, or undisclosed
anonymisation. The sections above state what the paper says about the values and what is still
unexplained.

<!-- rngdetect-kit:start -->
## Generator details

Every block the `rngdetect` screen matched in this paper, with the call that regenerates it.
`rngdetect_replay_kit/` replays each block in a fresh session and checks it cell by cell against the
published values (`published_values.csv` gives each value's sheet and cell). The kit is
written automatically from the screen's fits and covers only those blocks; the sections above
cover the rest of the reproduction.

| block | where | Python (NumPy) | MATLAB / R | stream positions | values reproduced |
|---|---|---|---|---|---|
| F1B1 | mmc4.xls [Sheet1], column 'TIGIT+PD1-Treg' | `np.random.seed(42)`, then `np.random.normal(54.93, 9.76, 30)` | — | 14–29 | 16 of 16 |
| F1B2 | mmc4.xls [Sheet1], column 'TIGIT+PD1+Treg' | `np.random.seed(42)`, then `1.76 + 2.58 * np.random.random_sample(16)` | `rng(42)`, then `1.76 + 2.58 * rand(16, 1)` | 1–15 | 15 of 15 |
| F1B3 | mmc4.xls [Sheet1], column 'TIGIT-PD1+Treg' | `np.random.seed(42)`, then `0.44 + 1.4 * np.random.random_sample(56)` | `rng(42)`, then `0.44 + 1.4 * rand(56, 1)` | 41–55 | 15 of 15 |

- **Stream positions** are 0-based draws after seeding. A block starting at position *k* takes
  the values that follow the first *k* draws; the code draws through the block's last position
  and keeps the block's slice (see `replay.py`).
- **Consecutive blocks.** Blocks under one seed whose positions follow on from each other are
  consistent with one run of the generator drawing them in order.
- **Normal draws** count standard-normal values (NumPy's legacy polar method, generated in pairs).
- **MATLAB.** `rng(seed); rand` gives the same stream as NumPy's `RandomState(seed).random_sample`;
  `rng('default')` is seed 5489. `replay.m` runs in MATLAB and in GNU Octave (Octave loads the
  MT19937 state file).
<!-- rngdetect-kit:end -->

## Files

| file | contents |
|---|---|
| `README.md` | this write-up |
| `mmc4_sheet1.csv` | Sheet1 of `mmc4.xls`, transcribed, all 56 rows and 50 columns |
| `replay.py` | regenerates the 72 cells with NumPy, compares them, writes `compare.csv` |
| `compare.csv` | published, exact generated value and difference for every cell |
| `checks.py` | the supporting observations above, no generator needed beyond NumPy |
| `screen/` | `rngdetect` screen inputs and outputs for the 18-row table and the KLRG1 search |
| `requirements.txt` | `numpy` |
| `sources/` | the downloaded workbook and article XML; not committed |
| `rngdetect_replay_kit/` | the `rngdetect` replay kit: `published_values.csv` (each matched value with its sheet and cell), `replay.py`, `replay.m` (MATLAB/Octave), and the `compare.csv` they write |

## Run

```
pip install -r requirements.txt
python replay.py
python checks.py
cd rngdetect_replay_kit && python replay.py && octave --no-gui --quiet replay.m
```

**Funding stated** (Funding). "This study was supported by the STI2030-Major Projects (grant no. 2021ZD0202001) and the National High-Level Hospital Clinical Research Fund (grant no. 2022-PUMCH-B-093)."

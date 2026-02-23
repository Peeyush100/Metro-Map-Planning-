# Metro Line Path Solver via SAT


---

## How It Works

```
.city file  ──▶  encoder.py  ──▶  .satinput (CNF)  ──▶  MiniSat  ──▶  .satoutput
                     │                                                        │
                     └─── .varmap ────────────────────────────────────────────▶  decoder.py  ──▶  .metromap
```

1. **Encoder** reads a `.city` problem file and produces a DIMACS CNF formula (`.satinput`) together with a variable map (`.varmap`) that names each Boolean variable.
2. **MiniSat** (external binary) solves the CNF and writes its output to `.satoutput` (`SAT`/`UNSAT` + satisfying assignment).
3. **Decoder** rebuilds the path for each metro line from the SAT model and writes direction sequences to a `.metromap` file.
4. **Solver** (`solver.py`) is an all-in-one, single-command alternative that runs the full pipeline internally without intermediate files on disk.

---

## File Overview

| File | Purpose |
|---|---|
| `encoder.py` | Translates a `.city` problem into a DIMACS CNF formula |
| `decoder.py` | Translates MiniSat output back into metro line move sequences |
| `solver.py` | Self-contained end-to-end solver (encode → MiniSat → decode) |
| `run1.sh` | Shell helper: runs **encoder** on a test case |
| `run2.sh` | Shell helper: runs **decoder** on a test case |
| `compile.sh` | Makes `run1.sh` and `run2.sh` executable |
| `visualiser.py` | Renders the solved metro map with Matplotlib |
| `format_checker.py` | Validates a `.metromap` solution file |
| `testcase_gen.py` | Generates random `.city` problem files |
| `*.city` | Problem input files (grid size, line endpoints, optional popular cells) |
| `*.satinput` / `*.cnf` | Generated CNF formulae (input for MiniSat) |
| `*.satoutput` / `*.out` | MiniSat output files |
| `*.varmap` | Variable name → integer mappings produced by the encoder |
| `*.metromap` | Final solution: one move sequence per metro line |
| `*.sol` | Alternate solution file produced by some runs |

---

## Problem Format

### `.city` file

```
<scenario>          # 1 = basic, 2 = with popular cells
N M K J [P]         # grid width, height, #lines, max turns per line, #popular cells
sx sy ex ey         # start and end coords for line 0  (one row per line)
...
px py ...           # popular cell coords (scenario 2 only)
```

**Scenario 1** — Route `K` metro lines from their start to their end cell on an `N×M` grid such that:
- Lines do not share any cell.
- Each line makes at most `J` turns.

**Scenario 2** — Same as Scenario 1 but every *popular cell* must be visited by at least one line.

### `.metromap` file (output)

One row per metro line. Each row is a space-separated sequence of moves (`L`, `R`, `U`, `D`) followed by `0`. If the problem is unsatisfiable the file contains a single `0`.

```
R R D D R 0
U U U L L 0
```

---

## Requirements

- **Python 3.7+**
- **MiniSat** – must be on your `$PATH`
  - Linux: `sudo apt install minisat`
  - macOS: `brew install minisat`
- **Matplotlib** (optional, for visualiser only): `pip install matplotlib`

---

## Running

### Option A — Two-step pipeline (encoder + MiniSat + decoder)

```bash
# Step 0 – make scripts executable (first time only)
bash compile.sh

# Step 1 – encode the problem
./run1.sh easy_sat_000
# Produces: easy_sat_000.satinput  easy_sat_000.varmap

# Step 2 – run MiniSat manually
minisat easy_sat_000.satinput easy_sat_000.satoutput

# Step 3 – decode the solution
./run2.sh easy_sat_000
# Produces: easy_sat_000.metromap
```

### Option B — All-in-one solver

```bash
python3 solver.py easy_sat_000.city easy_sat_000.metromap
```

This handles encoding, solving, and decoding in a single command. Requires MiniSat to be on your `$PATH`.

### Visualise a solution

```bash
python3 visualiser.py easy_sat_000.city easy_sat_000.metromap
```

### Validate a solution

```bash
python3 format_checker.py easy_sat_000.city easy_sat_000.metromap
```

### Generate a random test case

```bash
python3 testcase_gen.py
```

---

## Included Test Cases

| Name | Description |
|---|---|
| `easy_sat_000` | Small 10×10 grid, 3 lines, 1 max turn — **SAT** |
| `complex_test_000` | Larger grid, tighter constraints |
| `labyrinth_test_000` | Narrow corridor layout |
| `medium_sat.city_000` | Medium-difficulty scenario |

# N-body Performance Study

For my 2024–25 MSc Performance Programming coursework at the University of
Edinburgh, I profiled a C gravitational solver on Cirrus. The supplied version
stored particle-pair separations for a later pass. I changed it to accumulate
forces as it computed each interaction and grouped the pair loops into blocks
to reuse values in cache.

In a [follow-up on an Apple M1](#fresh-local-comparison), the median runtime
for 20 steps fell from **13.32 s to 0.78 s**. Both builds used the same 4,096
particles and compiler flags. I timed five fresh processes per build, each
calling the solver once. The [raw timings](data/local-comparison.json) and
Python plotting script are included here. The C implementations are in the
coursework archive.

<picture>
  <source media="(max-width: 767px)" srcset="figures/m1-solver-timings-mobile.png">
  <img src="figures/m1-solver-timings.png" alt="Apple M1 runtime samples for the supplied and submitted solvers. Across five runs per build, the medians were 13.32 and 0.78 seconds, respectively.">
</picture>

Dots mark individual local timings and diamonds mark the medians.

## What changed

The supplied solver computed and stored particle-pair separations before a
later pass accumulated forces. The submitted version computed each pair's
interaction when needed and updated both particles' forces. It grouped the
pair loops into blocks and cached reused values. The number of pair
interactions still grows quadratically. The optimization changes the memory
access pattern and the order of floating-point operations.

## Cirrus coursework results

| 500-step configuration | Reported runtime |
| --- | ---: |
| Unoptimised baseline (`-O0`) | 705.92 s |
| Compiler optimisation (`-O3 -ipo`) | 96.49 s |
| Manual optimisation and loop fusion | 58.10 s |
| Tiling and aliasing changes | 32.96 s |
| Further arithmetic and aliasing changes | 22.02 s |
| Exploratory fast-math and host flags | 18.31 s |

These are the six stages in the submitted report's summary table. The
96.49-to-18.31-second comparison spans several source changes and a change
in compiler settings. The archived 100-step snapshot is byte-identical to
its saved reference. An equivalent-time reference is unavailable for the
later snapshots.

<details>
<summary>See the complete Cirrus and Apple M1 timing figure</summary>

![Two panels showing the six historical Cirrus stage runtimes and the five Apple M1 timing samples per build.](figures/performance.png)

</details>

## Fresh local comparison

On an Apple M1, both C builds ran the same 4,096-particle input with identical
Apple Clang flags. Across five fresh processes per implementation, the median
runtime for the first 20 steps was **13.32 s for the supplied version**
and **0.78 s for the submitted version** (17.1× ratio).

Both builds produced byte-identical serialized snapshots at 20 and 100 steps.
The 100-step output also matched the saved reference. Neither build reported a
collision in these runs, so the check covers this input's collision-free
trajectory. Both timings include the full solver call, including memory
allocations and progress logging.

The archived driver normally calls the solver five times. I used one call
per process because the saved optimized source can use uninitialised
coefficients on a later call at the same timestep. This limits the fresh
measurement to a single call. The chart and tables report the Cirrus and Mac
experiments independently.

## Recreate the figures

Python 3.11 was used for this case study.

```sh
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
python scripts/render_readme_figures.py readme-figures
python scripts/plot_results.py
```

The README renderer reads the [saved Apple M1 timings](data/local-comparison.json),
checks the medians against the individual samples, and writes the desktop and
mobile PNGs to a new output directory. The combined plotting script reads the
[Cirrus timing table](data/cirrus-stages.csv) and the local timings to regenerate
the PNG and SVG in `figures/`. These commands recreate the charts from recorded
timings. Rerunning the original C solvers requires the coursework archive.
See the [archive check](data/archive-check.json) for the snapshot comparison and
the [measurement method](docs/method.md) for the controlled conditions.

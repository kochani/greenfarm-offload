# GreenFarm-Offload

Energy-aware task offloading for green edge computing in smart agriculture.
Code that reproduces every number, table and figure of the paper
*GreenFarm-Offload: Energy-Aware Task Offloading for Green Edge Computing in Smart Agriculture*.

> **Scope.** This is a simulation study. All hardware, radio and price parameters are
> assumptions (`greenfarm/config.py`). No dataset is used or redistributed, and no field
> data were collected.

## Repository layout

| File | Role | Paper |
|---|---|---|
| `greenfarm/config.py` | all parameters, workloads, weights | Table I |
| `greenfarm/workloads.py` | payload and uplink-rate sampling | Sec. IV-A |
| `greenfarm/costs.py` | energy, latency, cost of both venues | Eq. (1), (2) |
| `greenfarm/policies.py` | baselines and GreenFarm routing rule | Eq. (3), Algorithm 1 |
| `greenfarm/experiments.py` | five experiments, one CSV each | Sec. V |
| `run_all.py` | command-line runner | - |
| `make_report.py` | figures (PNG) and `RESULTS.md` | Tables II-V, Figs. 2-5 |
| `tests/test_costs.py` | unit tests of the cost model and rule | - |
| `paper/` | LaTeX source, bibliography, plot data | - |

## Requirements

- Python 3.10 or newer
- `numpy`, `matplotlib`, `pytest` (pinned minimums in `requirements.txt`)
- Optional, to rebuild the PDF: a TeX Live installation with `IEEEtran`, `pgfplots`, `algorithms`

## Step by step

```bash
# 1. Get the code
git clone https://github.com/<your-user>/greenfarm-offload.git
cd greenfarm-offload

# 2. Create an isolated environment
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate

# 3. Install the requirements
python -m pip install -r requirements.txt

# 4. Check the install (6 tests, under a second)
python -m pytest -q

# 5. Smoke test (about 10 s)
python run_all.py --quick && python make_report.py

# 6. Full reproduction (20 seeds x 10,000 tasks, about 2-3 min)
python run_all.py
python make_report.py
```

Outputs: `results/*.csv` (raw numbers), `figures/*.png`, `RESULTS.md` (tables and findings).
The seeds are fixed (`1000+s`, `2000+s`, ...), so two runs give identical CSV files.

## Rebuild the paper

```bash
cd paper
pdflatex greenfarm_ieee_final && bibtex greenfarm_ieee_final \
  && pdflatex greenfarm_ieee_final && pdflatex greenfarm_ieee_final
```

The plot data (`paper/ch_*.dat`, `pareto.dat`) were exported from `results/*.csv`.

## Limitations

Assumed parameters; model accuracy not simulated; no battery recharge, queueing or local
retry after a failed transfer; one edge node; GreenFarm-E weights chosen after a first run on
the same simulator. See the paper's Discussion.

## Citation

See `CITATION.cff`. Add the Zenodo DOI here once the release is archived.

## License

MIT, see `LICENSE`.

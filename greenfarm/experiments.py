"""The five experiments reported in the paper. Each writes one CSV."""
import csv
import os

import numpy as np

from .config import POLICIES, WORKLOADS, workload, PARAMS
from .policies import run_policy, summarise
from .workloads import sample_tasks


def _agg(rows):
    out = {}
    for k in rows[0]:
        a = np.array([r[k] for r in rows])
        out[k] = a.mean()
        out[k + "_ci"] = 1.96 * a.std(ddof=1) / np.sqrt(len(a)) if len(a) > 1 else 0.0
    return out


def _write(outdir, name, header, rows):
    with open(os.path.join(outdir, name), "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(header)
        w.writerows(rows)


def exp_main(outdir, n_tasks, seeds):
    """Exp 1: all policies on W1 and W2 at the default 1 Mbit/s median rate."""
    rows = []
    for wl in WORKLOADS:
        for pol in POLICIES:
            runs = []
            for s in range(seeds):
                rng = np.random.default_rng(1000 + s)
                pay, rate = sample_tasks(wl, n_tasks, rng)
                runs.append(summarise(run_policy(pol, wl, pay, rate, rng=rng)))
            a = _agg(runs)
            rows.append([wl, pol] + [round(a[k], 4) for k in
                        ("E_mJ", "E_mJ_ci", "T_ms", "T_ms_ci", "C_uUSD",
                         "DSR", "DSR_ci", "off")])
    _write(outdir, "main.csv", ["wl", "policy", "E_mJ", "E_ci", "T_ms", "T_ci",
                                "C_uUSD", "DSR", "DSR_ci", "off"], rows)


def exp_channel(outdir, n_tasks, seeds):
    """Exp 2: sweep the median uplink rate (W1)."""
    rows = []
    for med in [5e4, 1e5, 2e5, 5e5, 1e6, 2e6, 5e6]:
        for pol in POLICIES:
            runs = []
            for s in range(seeds):
                rng = np.random.default_rng(2000 + s)
                pay, rate = sample_tasks("W1", n_tasks, rng, rate_median=med)
                runs.append(summarise(run_policy(pol, "W1", pay, rate, rng=rng)))
            a = _agg(runs)
            rows.append([med / 1e3, pol, round(a["E_mJ"], 3),
                         round(a["DSR"], 3), round(a["off"], 3)])
    _write(outdir, "channel.csv", ["rate_kbps", "policy", "E_mJ", "DSR", "off"], rows)


def exp_weights(outdir, n_tasks, seeds):
    """Exp 3: sweep (w_E, w_T, w_Phi) for GreenFarm (W1)."""
    grid = [(0.8, 0.1, 0.1), (0.6, 0.2, 0.2), (0.5, 0.3, 0.2), (0.34, 0.33, 0.33),
            (0.2, 0.6, 0.2), (0.1, 0.8, 0.1), (0.2, 0.2, 0.6), (0.1, 0.1, 0.8)]
    rows = []
    for w in grid:
        runs = []
        for s in range(seeds):
            rng = np.random.default_rng(3000 + s)
            pay, rate = sample_tasks("W1", n_tasks, rng)
            runs.append(summarise(run_policy("GFE", "W1", pay, rate, weights=w)))
        a = _agg(runs)
        rows.append([*w, round(a["E_mJ"], 3), round(a["T_ms"], 3),
                     round(a["C_uUSD"], 4), round(a["DSR"], 3), round(a["off"], 3)])
    _write(outdir, "weights.csv", ["wE", "wT", "wC", "E_mJ", "T_ms", "C_uUSD",
                                   "DSR", "off"], rows)


def exp_battery(outdir, seeds, budget_j=2000.0):
    """Exp 4: tasks served before a 2 kJ energy budget runs out (no harvesting)."""
    rows = []
    for wl in WORKLOADS:
        for pol in POLICIES:
            served = []
            for s in range(seeds):
                rng = np.random.default_rng(4000 + s)
                pay, rate = sample_tasks(wl, 200_000, rng)
                if pol.startswith("GF"):          # python loop: shorter stream
                    r = run_policy(pol, wl, pay[:20_000], rate[:20_000])
                else:
                    r = run_policy(pol, wl, pay, rate, rng=rng)
                cum = np.cumsum(r["E"])
                if cum[-1] < budget_j:            # stream too short: extrapolate
                    served.append(budget_j / max(r["E"].mean(), 1e-9))
                else:
                    served.append(int(np.searchsorted(cum, budget_j)))
            ci = 1.96 * float(np.std(served, ddof=1)) / np.sqrt(len(served)) \
                if len(served) > 1 else 0.0
            rows.append([wl, pol, round(float(np.mean(served)), 1), round(ci, 1)])
    _write(outdir, "battery.csv", ["wl", "policy", "tasks", "tasks_ci"], rows)


def exp_ablation(outdir, n_tasks, seeds):
    """Exp 5: remove the hard deadline rule (lines 3-4 of Algorithm 1)."""
    rows = []
    for dl in (1.5, 1.0, 0.9):
        for name in ("GFE", "GFE_NG"):
            runs = []
            for s in range(seeds):
                rng = np.random.default_rng(5000 + s)
                pay, rate = sample_tasks("W1", n_tasks, rng)
                runs.append(summarise(run_policy(name, "W1", pay, rate,
                                                 deadline_s=dl)))
            a = _agg(runs)
            rows.append([name, dl, round(a["E_mJ"], 3), round(a["DSR"], 3),
                         round(a["DSR_ci"], 3)])
    _write(outdir, "ablation.csv", ["variant", "deadline_s", "E_mJ", "DSR",
                                    "DSR_ci"], rows)


def write_derived(outdir):
    t1 = workload("W1")["macs"] / PARAMS["edge_macs_per_s"]
    t2 = workload("W2")["macs"] / PARAMS["edge_macs_per_s"]
    rows = [["W1_local_time_s", t1], ["W1_local_energy_J", t1 * PARAMS["edge_p_active_w"]],
            ["W2_local_time_s", t2], ["W2_local_energy_J", t2 * PARAMS["edge_p_active_w"]],
            ["cloud_cost_W1_uUSD", PARAMS["cloud_price_per_h"] / 3600
             * PARAMS["cloud_service_s"]["W1"] * 1e6]]
    _write(outdir, "derived.csv", ["name", "value"], rows)

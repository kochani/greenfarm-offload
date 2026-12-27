#!/usr/bin/env python3
"""Run all experiments and write CSV files to results/.

    python run_all.py              # full run (20 seeds x 10,000 tasks, ~3 min)
    python run_all.py --quick      # smoke test (3 seeds x 1,000 tasks, ~10 s)
"""
import argparse
import os

from greenfarm import experiments as ex


def main():
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--tasks", type=int, default=10_000, help="tasks per run")
    ap.add_argument("--seeds", type=int, default=20, help="independent seeds")
    ap.add_argument("--out", default="results", help="output directory")
    ap.add_argument("--quick", action="store_true", help="3 seeds x 1000 tasks")
    a = ap.parse_args()
    if a.quick:
        a.tasks, a.seeds = 1_000, 3
    os.makedirs(a.out, exist_ok=True)
    print(f"tasks={a.tasks} seeds={a.seeds} out={a.out}")
    for name, fn, args in (("main", ex.exp_main, (a.tasks, a.seeds)),
                           ("channel", ex.exp_channel, (a.tasks, a.seeds)),
                           ("weights", ex.exp_weights, (a.tasks, a.seeds)),
                           ("battery", ex.exp_battery, (a.seeds,)),
                           ("ablation", ex.exp_ablation, (a.tasks, a.seeds))):
        print(f"  [{name}] ...", flush=True)
        fn(a.out, *args)
    ex.write_derived(a.out)
    print("done. Next: python make_report.py")


if __name__ == "__main__":
    main()

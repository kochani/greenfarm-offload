"""Baselines and the GreenFarm-Offload routing rule (paper Algorithm 1)."""
from collections import deque

import numpy as np

from .config import GF_WEIGHTS, WINDOW, workload
from .costs import venue_costs


class Window:
    """Sliding min-max normaliser over the last WINDOW values."""

    def __init__(self, size=WINDOW):
        self.q = deque(maxlen=size)

    def push(self, v):
        self.q.append(v)

    def norm(self, v):
        if not self.q:
            return 0.0
        lo, hi = min(self.q), max(self.q)
        return 0.0 if hi - lo < 1e-12 else (v - lo) / (hi - lo)


def greenfarm_route(E0, T0, C0, E1, T1, C1, d, weights, guard=True):
    """Algorithm 1. Returns x (1 = offload) for every task in order.

    Lines 3-4 of the paper: if only one venue meets the deadline, take it.
    Otherwise: x = 1[ C(1) < C(0) ] with
    C(x) = wE*E~(x) + wT*T~(x) + wPhi*Phi~(x)                          Eq. (3)
    and ~ = min-max normalisation over the last W tasks (both venues).
    """
    wE, wT, wC = weights
    we, wt, wc = Window(), Window(), Window()
    n = len(E0)
    x = np.zeros(n, dtype=int)
    for k in range(n):
        for win, a, b in ((we, E0[k], E1[k]), (wt, T0[k], T1[k]),
                          (wc, C0[k], C1[k])):
            win.push(a)
            win.push(b)
        ok0, ok1 = T0[k] <= d, T1[k] <= d
        if not guard:
            ok0 = ok1 = True
        if ok0 and not ok1:
            x[k] = 0
        elif ok1 and not ok0:
            x[k] = 1
        else:
            c0 = wE * we.norm(E0[k]) + wT * wt.norm(T0[k]) + wC * wc.norm(C0[k])
            c1 = wE * we.norm(E1[k]) + wT * wt.norm(T1[k]) + wC * wc.norm(C1[k])
            x[k] = int(c1 < c0)
    return x


def run_policy(name, wl, payload, rate, weights=None, rng=None, deadline_s=None):
    """Route all tasks with policy `name`; return per-task arrays."""
    E0, T0, C0, E1, T1, C1, fail = venue_costs(wl, payload, rate, deadline_s)
    d = workload(wl, deadline_s)["deadline_s"]
    n = len(payload)
    if name == "FL":
        x = np.zeros(n, dtype=int)
    elif name == "FC":
        x = np.ones(n, dtype=int)
    elif name == "RND":
        x = (rng.random(n) < 0.5).astype(int)
    elif name == "LO":
        x = (T1 < T0).astype(int)
    elif name == "EO":
        x = (E1 < E0).astype(int)
    elif name.startswith("GF"):
        w = GF_WEIGHTS[name.split("_")[0]] if weights is None else weights
        x = greenfarm_route(E0, T0, C0, E1, T1, C1, d, w,
                            guard=not name.endswith("_NG"))
    else:
        raise ValueError(f"unknown policy {name}")
    e = np.where(x == 1, E1, E0)
    t = np.where(x == 1, T1, T0)
    c = np.where(x == 1, C1, C0)
    miss = (t > d) | ((x == 1) & fail)
    return dict(E=e, T=t, C=c, miss=miss, x=x)


def summarise(r):
    return dict(E_mJ=r["E"].mean() * 1e3, T_ms=r["T"].mean() * 1e3,
                C_uUSD=r["C"].mean() * 1e6, DSR=100 * (1 - r["miss"].mean()),
                off=100 * r["x"].mean())

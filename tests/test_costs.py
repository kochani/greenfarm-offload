import numpy as np
from greenfarm.costs import venue_costs
from greenfarm.policies import Window, run_policy
from greenfarm.config import PARAMS


def test_w1_local_energy_matches_paper():
    e0, t0, *_ = venue_costs("W1", np.array([50e3]), np.array([1e6]))
    assert abs(t0[0] - 0.75) < 1e-9          # 300e6 MAC / 0.4e9 MAC/s
    assert abs(e0[0] - 0.9) < 1e-9           # 0.75 s * 1.2 W


def test_offload_energy_eq1():
    payload, rate = np.array([100e3]), np.array([1e6])
    _, _, _, e1, t1, _, fail = venue_costs("W1", payload, rate)
    tx = 100e3 * 8 / 1e6
    assert abs(e1[0] - (PARAMS["p_tx_w"] * tx + PARAMS["radio_overhead_j"])) < 1e-9
    assert not fail[0]


def test_timeout_flags_failure():
    *_, fail = venue_costs("W1", np.array([100e3]), np.array([1e3]))
    assert fail[0]


def test_window_norm_bounds():
    w = Window()
    for v in (1.0, 3.0, 2.0):
        w.push(v)
    assert w.norm(1.0) == 0.0 and w.norm(3.0) == 1.0


def test_guard_forces_local_when_cloud_late():
    rng = np.random.default_rng(0)
    pay, rate = np.full(200, 100e3), np.full(200, 20e3)   # very slow link
    r = run_policy("GFE", "W1", pay, rate)
    assert r["x"].sum() == 0 and r["miss"].sum() == 0


def test_w2_never_offloads_by_default():
    pay, rate = np.full(200, 1536.0), np.full(200, 1e6)
    assert run_policy("GFE", "W2", pay, rate)["x"].sum() == 0

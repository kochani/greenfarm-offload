"""Per-task energy / latency / cost of both venues (paper Section III-B)."""
import numpy as np
from .config import PARAMS, workload


def venue_costs(wl, payload, rate, deadline_s=None):
    """Return (E0, T0, C0, E1, T1, C1, fail) for local (0) and cloud (1).

    Local   : T0 = s / mu ;  E0 = P_c * T0 ;  C0 = 0
    Offload : transfer = min(8*payload / R, theta)                     (timeout)
              E1 = P_tx * transfer + E_0                              Eq. (1)
              T1 = tau_0 + transfer + rho + sigma                     Eq. (2)
              C1 = pi * sigma / 3600
    fail    : True when the transfer hit the timeout (counted as a miss).
    """
    w = workload(wl, deadline_s)
    t_loc = w["macs"] / PARAMS["edge_macs_per_s"]
    e0 = np.full_like(payload, t_loc * PARAMS["edge_p_active_w"], dtype=float)
    t0 = np.full_like(payload, t_loc, dtype=float)
    c0 = np.zeros_like(payload, dtype=float)

    t_tx = payload * 8.0 / rate
    fail = t_tx > PARAMS["timeout_s"]
    t_tx = np.minimum(t_tx, PARAMS["timeout_s"])
    sigma = PARAMS["cloud_service_s"][wl]
    e1 = PARAMS["p_tx_w"] * t_tx + PARAMS["radio_overhead_j"]
    t1 = PARAMS["radio_overhead_s"] + t_tx + PARAMS["rtt_s"] + sigma
    c1 = np.full_like(payload, PARAMS["cloud_price_per_h"] / 3600.0 * sigma,
                      dtype=float)
    return e0, t0, c0, e1, t1, c1, fail

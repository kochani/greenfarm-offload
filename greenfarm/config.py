"""All simulation parameters (paper Table I). Every value is an ASSUMPTION."""
from copy import deepcopy

PARAMS = dict(
    edge_macs_per_s=0.4e9,     # mu     : effective edge throughput (MAC/s)
    edge_p_active_w=1.2,       # P_c    : incremental compute power (W)
    p_tx_w=0.5,                # P_tx   : transmit power (W)
    radio_overhead_j=0.25,     # E_0    : radio wake-up + tail energy (J)
    radio_overhead_s=0.10,     # tau_0  : connection set-up delay (s)
    rate_median_bps=1.0e6,     # R_med  : median uplink rate (bit/s)
    rate_sigma_ln=0.9,         # std of ln(R)
    timeout_s=10.0,            # theta  : transfer timeout (s)
    rtt_s=0.08,                # rho    : round-trip time (s)
    cloud_service_s={"W1": 0.25, "W2": 0.01},   # sigma : cloud service time (s)
    cloud_price_per_h=0.0416,  # pi     : instance price (USD / hour)
)

WINDOW = 64                    # W : sliding normalisation window (tasks)

# W1: leaf-image classifier (MobileNetV2-class, 300 M MAC, 20-120 kB JPEG)
# W2: 48 h x 8 channel float32 window (1536 B), 3-layer LSTM(128) ~ 16 M MAC
WORKLOADS = {
    "W1": dict(payload_bytes=(20e3, 120e3), macs=300e6, deadline_s=1.5),
    "W2": dict(payload_bytes=(1536, 1536), macs=16e6, deadline_s=30.0),
}

# (w_E, w_T, w_Phi)
GF_WEIGHTS = {"GFB": (0.5, 0.3, 0.2), "GFE": (0.8, 0.1, 0.1)}

POLICIES = ["FL", "FC", "RND", "LO", "EO", "GFB", "GFE"]
POLICY_NAMES = {"FL": "Full-Local", "FC": "Full-Cloud", "RND": "Random",
                "LO": "Latency-Only", "EO": "Energy-Only",
                "GFB": "GreenFarm-B", "GFE": "GreenFarm-E"}


def workload(name, deadline_s=None):
    """Return a copy of a workload definition, optionally with a new deadline."""
    w = deepcopy(WORKLOADS[name])
    if deadline_s is not None:
        w["deadline_s"] = deadline_s
    return w

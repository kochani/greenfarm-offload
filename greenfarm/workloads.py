"""Task sampling: payload sizes and instantaneous uplink rates."""
import numpy as np
from .config import PARAMS, workload


def sample_tasks(wl, n, rng, rate_median=None):
    """Draw n payloads (bytes) and uplink rates (bit/s).

    Payload ~ Uniform(lo, hi) (constant for W2);
    ln R ~ Normal(ln R_med, sigma^2)  (log-normal fading, assumed).
    """
    lo, hi = workload(wl)["payload_bytes"]
    payload = rng.uniform(lo, hi, n) if hi > lo else np.full(n, float(lo))
    med = rate_median or PARAMS["rate_median_bps"]
    rate = np.exp(rng.normal(np.log(med), PARAMS["rate_sigma_ln"], n))
    return payload, rate

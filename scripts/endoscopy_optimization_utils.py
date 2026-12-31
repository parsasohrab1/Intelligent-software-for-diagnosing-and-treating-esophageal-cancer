"""Pure, network-free development-set weighting and threshold selection."""
import numpy as np


def weights(strata):
    strata = np.asarray(strata)
    return np.array([len(strata) / (len(np.unique(strata)) * sum(strata == s)) for s in strata])


def operating_rates(y, p, strata, t):
    y, p, strata = np.asarray(y), np.asarray(p), np.asarray(strata)
    actual = {"eec_positive": 1, "gastro_normal": 0, "ugiad_positive": 1, "ugiad_normal": 0}
    values = {}
    for s, label in actual.items():
        mask = strata == s
        if not mask.any() or not np.all(y[mask] == label):
            raise ValueError("Invalid validation stratum")
        values[s] = float(((p[mask] >= t) == label).mean())
    return values


def choose_operation(y, p, strata):
    if not np.isfinite(p).all() or (p < 0).any() or (p > 1).any():
        raise ValueError("Invalid probabilities")

    def rank(t):
        rates = list(operating_rates(y, p, strata, t).values())
        return (min(rates), np.mean(rates), -abs(t - 0.5), -t)

    t = float(max(np.unique(np.r_[0.0, 0.5, 1.0, p]), key=rank))
    return t, operating_rates(y, p, strata, t)

from collections import Counter
from math import log

def _safe_bin_probs(counter, bins, epsilon=1e-6):
    total = sum(counter.values())
    if total == 0:
        return {k: epsilon for k in bins}
    return {k: max(counter.get(k, 0)/total, epsilon) for k in bins}


def _population_stability_index(baseline, current):
    psi = 0.0
    for k, v1 in baseline.items():
        v2 = current.get(k, 1e-6)
        psi += (v1 - v2) * log(v1 / v2)
    return psi

baseline = Counter(['A']*30)
recent = Counter(['A']*10 + ['B']*20)
labels = set(baseline.keys()) | set(recent.keys())
base_probs = _safe_bin_probs(baseline, {k: 0 for k in labels})
recent_probs = _safe_bin_probs(recent, {k: 0 for k in labels})
print('base_probs:', base_probs)
print('recent_probs:', recent_probs)
print('psi:', _population_stability_index(base_probs, recent_probs))

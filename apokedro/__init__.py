"""Apokedro Decentralization Index.

A Python package for computing the Apokedro Index -- a game-theoretic
measure of governance decentralization based on minimal winning coalitions
and Nash equilibrium agreement probabilities.

Quick start::

    from apokedro import apokedro_index, compute_all_metrics

    result = apokedro_index([100, 50, 30, 20])
    print(result.apokedro_decentralized)  # 0.0 -- 1.0

    metrics = compute_all_metrics([100, 50, 30, 20])
    print(metrics.gini)
"""

from apokedro.index import Agent, ApokedroResult, apokedro_index
from apokedro.metrics import (
    MetricsResult,
    compute_all_metrics,
    gini_coefficient,
    hhi,
    nakamoto_coefficient,
    shannon_entropy,
)
from apokedro.binning import bin_medians

__version__ = "0.1.0"

__all__ = [
    # Core
    "apokedro_index",
    "ApokedroResult",
    "Agent",
    # Metrics
    "compute_all_metrics",
    "MetricsResult",
    "gini_coefficient",
    "nakamoto_coefficient",
    "hhi",
    "shannon_entropy",
    # Binning
    "bin_medians",
    # Version
    "__version__",
]

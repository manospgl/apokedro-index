"""Additional decentralization metrics.

This module provides standard decentralization and concentration metrics
that complement the Apokedro Index:

- **Gini coefficient** -- inequality of voting-power distribution.
- **Nakamoto coefficient** -- minimum number of agents controlling >50 %.
- **HHI (Herfindahl--Hirschman Index)** -- market concentration.
- **Shannon entropy** -- information-theoretic diversity.
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Any, Dict, Sequence


@dataclass
class MetricsResult:
    """Container for standard decentralization metrics.

    Attributes:
        gini: Gini coefficient in [0, 1].  0 = perfect equality.
        nakamoto: Nakamoto coefficient (integer >= 1).
        hhi: Herfindahl--Hirschman Index in (0, 1].
        entropy: Shannon entropy in nats.
        normalized_entropy: Shannon entropy divided by ln(n).
    """

    gini: float
    nakamoto: int
    hhi: float
    entropy: float
    normalized_entropy: float

    def to_dict(self) -> Dict[str, Any]:
        """Return a plain dictionary representation."""
        return {
            "gini": self.gini,
            "nakamoto": self.nakamoto,
            "hhi": self.hhi,
            "entropy": self.entropy,
            "normalized_entropy": self.normalized_entropy,
        }


def gini_coefficient(values: Sequence[float]) -> float:
    """Compute the Gini coefficient of a distribution.

    Uses the mean-absolute-difference formula:
    ``G = sum_i sum_j |x_i - x_j| / (2 * n * sum(x))``.

    Args:
        values: Non-negative values.

    Returns:
        Gini coefficient in [0, 1].

    Raises:
        ValueError: If the sequence is empty or all zeros.
    """
    vals = sorted(values)
    n = len(vals)
    if n == 0:
        raise ValueError("values must not be empty")
    total = sum(vals)
    if total == 0:
        raise ValueError("All values are zero; Gini is undefined")

    # Efficient O(n log n) formula using sorted values:
    # G = (2 * sum_i (i+1)*x_i) / (n * sum(x)) - (n + 1) / n
    cumulative = sum((i + 1) * v for i, v in enumerate(vals))
    return (2.0 * cumulative) / (n * total) - (n + 1) / n


def nakamoto_coefficient(values: Sequence[float]) -> int:
    """Compute the Nakamoto coefficient.

    The Nakamoto coefficient is the minimum number of entities whose
    combined share exceeds 50 % of the total.

    Args:
        values: Non-negative values (e.g., voting powers, stake).

    Returns:
        Nakamoto coefficient (integer >= 1).

    Raises:
        ValueError: If the sequence is empty or all zeros.
    """
    vals = sorted(values, reverse=True)
    n = len(vals)
    if n == 0:
        raise ValueError("values must not be empty")
    total = sum(vals)
    if total == 0:
        raise ValueError("All values are zero; Nakamoto is undefined")

    threshold = total / 2.0
    cumulative = 0.0
    for i, v in enumerate(vals):
        cumulative += v
        if cumulative > threshold:
            return i + 1
    return n


def hhi(values: Sequence[float]) -> float:
    """Compute the Herfindahl--Hirschman Index (HHI).

    HHI is the sum of squared market shares.  A value of 1 indicates
    a monopoly; values approaching 1/n indicate equal distribution.

    Args:
        values: Non-negative values.

    Returns:
        HHI in (0, 1].

    Raises:
        ValueError: If the sequence is empty or all zeros.
    """
    if len(values) == 0:
        raise ValueError("values must not be empty")
    total = sum(values)
    if total == 0:
        raise ValueError("All values are zero; HHI is undefined")

    return sum((v / total) ** 2 for v in values)


def shannon_entropy(values: Sequence[float]) -> float:
    """Compute the Shannon entropy (in nats).

    Args:
        values: Non-negative values (interpreted as weights / shares).

    Returns:
        Shannon entropy >= 0.

    Raises:
        ValueError: If the sequence is empty or all zeros.
    """
    if len(values) == 0:
        raise ValueError("values must not be empty")
    total = sum(values)
    if total == 0:
        raise ValueError("All values are zero; entropy is undefined")

    h = 0.0
    for v in values:
        if v > 0:
            p = v / total
            h -= p * math.log(p)
    return h


def compute_all_metrics(values: Sequence[float]) -> MetricsResult:
    """Compute all standard decentralization metrics at once.

    Args:
        values: Non-negative values (e.g., voting powers).

    Returns:
        A :class:`MetricsResult` containing Gini, Nakamoto, HHI,
        Shannon entropy, and normalized entropy.
    """
    n = len(values)
    g = gini_coefficient(values)
    nk = nakamoto_coefficient(values)
    h = hhi(values)
    ent = shannon_entropy(values)
    max_ent = math.log(n) if n > 1 else 1.0
    norm_ent = ent / max_ent if max_ent > 0 else 0.0

    return MetricsResult(
        gini=g,
        nakamoto=nk,
        hhi=h,
        entropy=ent,
        normalized_entropy=norm_ent,
    )

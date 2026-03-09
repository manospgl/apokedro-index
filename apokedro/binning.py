"""Histogram binning for large voting-power populations.

When the number of agents exceeds a practical limit for the combinatorial
leading-set search, this module compresses the distribution into a smaller
number of representative values using histogram-median binning.

The algorithm:

1. Divide the data into ``num_bins`` equal-width bins using
   :func:`numpy.histogram`.
2. For each non-empty bin, compute the median of the values that fall
   into that bin.
3. Return the list of bin medians (length <= ``num_bins``).
"""

from __future__ import annotations

from typing import List, Sequence

import numpy as np


def bin_medians(data: Sequence[float], num_bins: int = 22) -> List[float]:
    """Compress a distribution via histogram-median binning.

    Args:
        data: The original voting-power values.
        num_bins: Number of equal-width histogram bins.

    Returns:
        A list of median values, one per non-empty bin.  The length is
        at most ``num_bins``.

    Raises:
        ValueError: If *data* is empty or *num_bins* < 1.
    """
    if len(data) == 0:
        raise ValueError("data must not be empty")
    if num_bins < 1:
        raise ValueError("num_bins must be >= 1")

    arr = np.asarray(data, dtype=np.float64)
    hist, bin_edges = np.histogram(arr, bins=num_bins)

    medians: List[float] = []
    for i in range(num_bins):
        bin_data = arr[(arr >= bin_edges[i]) & (arr < bin_edges[i + 1])]
        if len(bin_data) > 0:
            medians.append(float(np.median(bin_data)))

    # The last bin in numpy.histogram is [edge[-2], edge[-1]] (closed on
    # the right).  Values exactly equal to the last edge are not captured
    # by the strict-less-than above, so handle them explicitly.
    last_bin_data = arr[arr == bin_edges[-1]]
    if len(last_bin_data) > 0 and len(medians) > 0:
        # Merge into the last existing bin's median (re-compute).
        combined = arr[(arr >= bin_edges[-2]) & (arr <= bin_edges[-1])]
        if len(combined) > 0:
            medians[-1] = float(np.median(combined))
    elif len(last_bin_data) > 0:
        medians.append(float(np.median(last_bin_data)))

    return medians

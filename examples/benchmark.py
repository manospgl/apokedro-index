"""Benchmark the Apokedro Index across various distributions.

Demonstrates how the index responds to different governance structures.

Run with:
    python examples/benchmark.py
"""

import time

from apokedro import apokedro_index, compute_all_metrics


DISTRIBUTIONS = {
    "Dictator (1 dominant)": [1000, 1, 1, 1, 1],
    "Oligarchy (2 dominant)": [100, 100, 1, 1, 1],
    "Moderate concentration": [50, 30, 20, 15, 10, 5],
    "Equal (5 agents)": [20, 20, 20, 20, 20],
    "Equal (10 agents)": [10] * 10,
    "Long tail": [100, 50, 25, 12, 6, 3, 2, 1, 1],
    "Whale + minnows": [500] + [1] * 20,
    "Two whales": [250, 250] + [1] * 15,
    "Uniform (20 agents)": [5] * 20,
}


def main():
    header = (
        f"{'Distribution':<30} "
        f"{'Apo_C':>8} "
        f"{'Apo_D':>8} "
        f"{'#LS':>6} "
        f"{'Gini':>8} "
        f"{'Naka':>6} "
        f"{'HHI':>8} "
        f"{'Time':>8}"
    )
    print(header)
    print("-" * len(header))

    for name, powers in DISTRIBUTIONS.items():
        t0 = time.perf_counter()
        result = apokedro_index(powers)
        elapsed = time.perf_counter() - t0

        metrics = compute_all_metrics(powers)

        print(
            f"{name:<30} "
            f"{result.apokedro_centralized:>8.4f} "
            f"{result.apokedro_decentralized:>8.4f} "
            f"{result.num_leading_sets:>6} "
            f"{metrics.gini:>8.4f} "
            f"{metrics.nakamoto:>6} "
            f"{metrics.hhi:>8.4f} "
            f"{elapsed * 1000:>7.1f}ms"
        )


if __name__ == "__main__":
    main()

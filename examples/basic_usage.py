"""Basic usage of the Apokedro Decentralization Index.

Run with:
    python examples/basic_usage.py
"""

from apokedro import apokedro_index, compute_all_metrics


def main():
    # --- Example 1: Simple distribution ---
    print("=" * 60)
    print("Example 1: A DAO with 4 voters")
    print("=" * 60)

    voting_powers = [100, 50, 30, 20]
    result = apokedro_index(voting_powers, include_sets=True)

    print(f"  Voting powers:          {voting_powers}")
    print(f"  Total voting power:     {sum(voting_powers)}")
    print(f"  Majority threshold:     {result.threshold}")
    print(f"  Number of leading sets: {result.num_leading_sets}")
    print(f"  Apokedro centralized:   {result.apokedro_centralized:.4f}")
    print(f"  Apokedro decentralized: {result.apokedro_decentralized:.4f}")
    print(f"  Leading sets:")
    for ls in result.leading_sets or []:
        print(f"    {ls}")
    print()

    # --- Example 2: Equal distribution (maximally decentralized) ---
    print("=" * 60)
    print("Example 2: Equal voting power (5 agents)")
    print("=" * 60)

    voting_powers = [20, 20, 20, 20, 20]
    result = apokedro_index(voting_powers)

    print(f"  Voting powers:          {voting_powers}")
    print(f"  Apokedro centralized:   {result.apokedro_centralized:.4f}")
    print(f"  Apokedro decentralized: {result.apokedro_decentralized:.4f}")
    print(f"  Number of leading sets: {result.num_leading_sets}")
    print()

    # --- Example 3: Single dictator (maximally centralized) ---
    print("=" * 60)
    print("Example 3: Single dictator")
    print("=" * 60)

    voting_powers = [1000, 1, 1, 1, 1]
    result = apokedro_index(voting_powers)

    print(f"  Voting powers:          {voting_powers}")
    print(f"  Apokedro centralized:   {result.apokedro_centralized:.4f}")
    print(f"  Apokedro decentralized: {result.apokedro_decentralized:.4f}")
    print(f"  Number of leading sets: {result.num_leading_sets}")
    print()

    # --- Example 4: All metrics ---
    print("=" * 60)
    print("Example 4: All decentralization metrics")
    print("=" * 60)

    voting_powers = [100, 50, 30, 20]
    metrics = compute_all_metrics(voting_powers)

    print(f"  Voting powers:          {voting_powers}")
    print(f"  Gini coefficient:       {metrics.gini:.4f}")
    print(f"  Nakamoto coefficient:   {metrics.nakamoto}")
    print(f"  HHI:                    {metrics.hhi:.4f}")
    print(f"  Shannon entropy:        {metrics.entropy:.4f} nats")
    print(f"  Normalized entropy:     {metrics.normalized_entropy:.4f}")


if __name__ == "__main__":
    main()

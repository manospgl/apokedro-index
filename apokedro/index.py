"""Core Apokedro Decentralization Index algorithm.

This module implements the Apokedro Index as described in:

    Papangelou, S. M. (2025). Decentralization in DAOs.
    PhD Thesis, University of Nicosia.

The algorithm finds all minimal winning coalitions (leading sets) in a
weighted-voting game, computes Nash equilibrium agreement probabilities
for each, and aggregates them into a single decentralization score.
"""

from __future__ import annotations

import math
from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional, Sequence, Tuple


# ---------------------------------------------------------------------------
# Agent
# ---------------------------------------------------------------------------

@dataclass(order=True)
class Agent:
    """A voting agent with an identifier and voting power.

    Agents are ordered by ``voting_power`` (descending sort is used
    internally by the leading-set search).

    Args:
        voting_power: The agent's voting weight (non-negative float).
        id: A 1-indexed identifier.
    """

    voting_power: float
    id: int = field(compare=False, default=0)

    def __repr__(self) -> str:
        return f"Agent(id={self.id}, vp={self.voting_power})"

    def __hash__(self) -> int:
        return hash((self.id, self.voting_power))


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _total_voting_power(agents: List[Agent]) -> float:
    """Return the sum of voting powers for a list of agents."""
    return sum(a.voting_power for a in agents)


def _calc_threshold(total_vp: float) -> float:
    """Calculate the majority threshold from total voting power.

    If ``total_vp / 2`` is an integer, the threshold is
    ``total_vp / 2 + 1``; otherwise it is ``ceil(total_vp / 2)``.

    Args:
        total_vp: Sum of all voting powers.

    Returns:
        The majority threshold.
    """
    half = total_vp / 2.0
    if half == int(half):  # half.is_integer() equivalent for floats
        return half + 1
    return math.ceil(half)


# ---------------------------------------------------------------------------
# Leading-set search (recursive depth-first with pruning)
# ---------------------------------------------------------------------------

def _get_leading_sets(
    init_set: List[Agent],
    vp_thres: float,
    depth: int,
) -> List[List[Agent]]:
    """Recursively find all minimal winning coalitions.

    A *leading set* (minimal winning coalition) is a subset of agents
    whose combined voting power meets or exceeds ``vp_thres``, and from
    which no single member can be removed without dropping below the
    threshold.

    Args:
        init_set: Available agents (will be sorted internally).
        vp_thres: Required voting-power threshold.
        depth: Current recursion depth (used only for debugging).

    Returns:
        A list of leading sets, where each leading set is a list of
        :class:`Agent` objects.  Duplicates may be present and should
        be removed by the caller.
    """
    lsets: List[List[Agent]] = []
    rset: List[Agent] = []

    if len(init_set) == 0:
        return []

    if _total_voting_power(init_set) < vp_thres:
        return []

    init_set = sorted(init_set, reverse=True)

    # --- Find single-agent winning sets ---
    for agent in init_set:
        if agent.voting_power >= vp_thres:
            lsets.append([agent])
        else:
            rset.append(agent)

    if len(lsets) == len(init_set):
        # Every agent individually meets the threshold.
        return lsets

    if len(lsets) > 0:
        rlsets0 = _get_leading_sets(rset, vp_thres, depth + 1)
        lsets.extend(rlsets0)

    fnode = init_set[0]
    rem_thres = vp_thres - fnode.voting_power

    if rem_thres <= 0:
        return lsets

    # Coalitions containing fnode with remaining agents from init_set[1:]
    rlsets = _get_leading_sets(init_set[1:], rem_thres, depth + 1)
    lsets.extend([fnode] + rl for rl in rlsets)

    if len(rset) < len(init_set):
        rlsets2 = _get_leading_sets(rset, rem_thres, depth + 1)
        lsets.extend([fnode] + rl for rl in rlsets2)

    # Coalitions that reach the full threshold without fnode
    rlsets3 = _get_leading_sets(init_set[1:], vp_thres, depth + 1)
    lsets.extend(rlsets3)

    return lsets


# ---------------------------------------------------------------------------
# Nash equilibrium P_agree
# ---------------------------------------------------------------------------

def _p_agree(coalition_size: int) -> float:
    """Compute the Nash equilibrium agreement probability.

    For a coalition of size *k*, the agreement probability is
    ``1 / 2^(k - 1)``.

    Args:
        coalition_size: Number of agents in the coalition.

    Returns:
        Agreement probability.
    """
    return 1.0 / (2 ** (coalition_size - 1))


# ---------------------------------------------------------------------------
# Deduplication
# ---------------------------------------------------------------------------

def _deduplicate_sets(lsets: List[List[Agent]]) -> List[List[Agent]]:
    """Remove duplicate leading sets.

    Two sets are considered equal if they contain exactly the same
    ``(id, voting_power)`` pairs, regardless of order.
    """
    seen: set = set()
    unique: List[List[Agent]] = []
    for ls in lsets:
        key = frozenset((a.id, a.voting_power) for a in ls)
        if key not in seen:
            seen.add(key)
            unique.append(ls)
    return unique


# ---------------------------------------------------------------------------
# Public result container
# ---------------------------------------------------------------------------

@dataclass
class ApokedroResult:
    """Container for the full output of :func:`apokedro_index`.

    Attributes:
        apokedro_centralized: Mean Nash-equilibrium agreement probability
            across all leading sets.  Ranges from 0 (fully decentralized)
            to 1 (fully centralized).
        apokedro_decentralized: ``1 - apokedro_centralized``.
        raw_p_agree_sum: Unnormalized sum of P_agree across leading sets
            (matches the original ``d_metric`` output).
        num_leading_sets: Number of unique minimal winning coalitions found.
        threshold: Majority voting-power threshold used.
        num_agents: Number of agents (after possible binning).
        was_binned: Whether histogram binning was applied.
        leading_sets: List of leading sets.  Each inner list contains
            ``(id, voting_power)`` tuples.  ``None`` if
            ``include_sets=False``.
    """

    apokedro_centralized: float
    apokedro_decentralized: float
    raw_p_agree_sum: float
    num_leading_sets: int
    threshold: float
    num_agents: int
    was_binned: bool
    leading_sets: Optional[List[List[Tuple[int, float]]]] = None

    def to_dict(self) -> Dict[str, Any]:
        """Return a plain dictionary representation of the result."""
        d: Dict[str, Any] = {
            "apokedro_centralized": self.apokedro_centralized,
            "apokedro_decentralized": self.apokedro_decentralized,
            "raw_p_agree_sum": self.raw_p_agree_sum,
            "num_leading_sets": self.num_leading_sets,
            "threshold": self.threshold,
            "num_agents": self.num_agents,
            "was_binned": self.was_binned,
        }
        if self.leading_sets is not None:
            d["leading_sets"] = self.leading_sets
        return d


# ---------------------------------------------------------------------------
# Main entry point
# ---------------------------------------------------------------------------

def apokedro_index(
    voting_powers: Sequence[float],
    *,
    max_agents: int = 28,
    threshold: Optional[float] = None,
    include_sets: bool = False,
) -> ApokedroResult:
    """Compute the Apokedro Decentralization Index.

    Args:
        voting_powers: A sequence of non-negative voting power values,
            one per agent.
        max_agents: If the number of agents exceeds this value, histogram
            binning is applied to compress the distribution.  Set to 0 to
            disable binning.
        threshold: Override the automatically computed majority threshold.
            When ``None`` (default), the threshold is derived from the
            total voting power.
        include_sets: If ``True``, the result includes the full list of
            leading sets (can be large).

    Returns:
        An :class:`ApokedroResult` with all computed values.

    Raises:
        ValueError: If ``voting_powers`` is empty or contains negative
            values.

    Example:
        >>> from apokedro import apokedro_index
        >>> result = apokedro_index([100, 50, 30, 20])
        >>> print(f"Decentralization: {result.apokedro_decentralized:.4f}")
    """
    powers = list(voting_powers)

    if len(powers) == 0:
        raise ValueError("voting_powers must not be empty")
    if any(v < 0 for v in powers):
        raise ValueError("voting_powers must be non-negative")

    # --- Optional binning for large populations ---
    was_binned = False
    if max_agents > 0 and len(powers) > max_agents:
        from apokedro.binning import bin_medians
        powers = bin_medians(powers, num_bins=max_agents)
        was_binned = True

    # --- Build agent list ---
    agents = [Agent(voting_power=vp, id=i + 1) for i, vp in enumerate(powers)]
    num_agents = len(agents)

    # --- Threshold ---
    total_vp = _total_voting_power(agents)
    if threshold is not None:
        vp_thres = float(threshold)
    else:
        vp_thres = _calc_threshold(total_vp)

    # --- Find leading sets ---
    raw_sets = _get_leading_sets(list(agents), vp_thres, 0)
    unique_sets = _deduplicate_sets(raw_sets)

    # --- Aggregate P_agree ---
    num_ls = len(unique_sets)
    if num_ls == 0:
        return ApokedroResult(
            apokedro_centralized=0.0,
            apokedro_decentralized=1.0,
            raw_p_agree_sum=0.0,
            num_leading_sets=0,
            threshold=vp_thres,
            num_agents=num_agents,
            was_binned=was_binned,
            leading_sets=[] if include_sets else None,
        )

    raw_sum = sum(_p_agree(len(s)) for s in unique_sets)
    centralized = raw_sum / num_ls
    decentralized = 1.0 - centralized

    # --- Optionally serialise leading sets ---
    sets_out: Optional[List[List[Tuple[int, float]]]] = None
    if include_sets:
        sets_out = [
            [(a.id, a.voting_power) for a in s] for s in unique_sets
        ]

    return ApokedroResult(
        apokedro_centralized=centralized,
        apokedro_decentralized=decentralized,
        raw_p_agree_sum=raw_sum,
        num_leading_sets=num_ls,
        threshold=vp_thres,
        num_agents=num_agents,
        was_binned=was_binned,
        leading_sets=sets_out,
    )

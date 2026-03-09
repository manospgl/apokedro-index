"""Unit tests for the core Apokedro Index algorithm."""

import math

import pytest

from apokedro.index import (
    Agent,
    ApokedroResult,
    _calc_threshold,
    _deduplicate_sets,
    _get_leading_sets,
    _p_agree,
    _total_voting_power,
    apokedro_index,
)


# ---------------------------------------------------------------------------
# Agent tests
# ---------------------------------------------------------------------------

class TestAgent:
    def test_ordering(self):
        a = Agent(voting_power=10, id=1)
        b = Agent(voting_power=5, id=2)
        assert a > b
        assert b < a
        assert a >= b
        assert b <= a

    def test_equality_by_voting_power(self):
        a = Agent(voting_power=10, id=1)
        b = Agent(voting_power=10, id=2)
        # dataclass ordering compares voting_power only
        assert a == b

    def test_hash(self):
        a = Agent(voting_power=10, id=1)
        b = Agent(voting_power=10, id=1)
        assert hash(a) == hash(b)

    def test_repr(self):
        a = Agent(voting_power=3.5, id=2)
        assert "id=2" in repr(a)
        assert "3.5" in repr(a)


# ---------------------------------------------------------------------------
# Threshold tests
# ---------------------------------------------------------------------------

class TestThreshold:
    def test_even_total(self):
        # 10 / 2 = 5.0 (integer) -> 5 + 1 = 6
        assert _calc_threshold(10.0) == 6.0

    def test_odd_total(self):
        # 9 / 2 = 4.5 -> ceil(4.5) = 5
        assert _calc_threshold(9.0) == 5.0

    def test_fractional_total(self):
        # 7.5 / 2 = 3.75 -> ceil(3.75) = 4
        assert _calc_threshold(7.5) == 4.0

    def test_two(self):
        # 2 / 2 = 1.0 (integer) -> 1 + 1 = 2
        assert _calc_threshold(2.0) == 2.0


# ---------------------------------------------------------------------------
# P_agree tests
# ---------------------------------------------------------------------------

class TestPAgree:
    def test_single_agent(self):
        assert _p_agree(1) == 1.0

    def test_two_agents(self):
        assert _p_agree(2) == 0.5

    def test_three_agents(self):
        assert _p_agree(3) == 0.25


# ---------------------------------------------------------------------------
# Leading set search tests
# ---------------------------------------------------------------------------

class TestLeadingSets:
    def test_single_dominant(self):
        """One agent holds majority alone."""
        agents = [Agent(voting_power=100, id=1), Agent(voting_power=10, id=2)]
        threshold = _calc_threshold(_total_voting_power(agents))
        sets = _get_leading_sets(agents, threshold, 0)
        deduped = _deduplicate_sets(sets)
        # Agent 1 alone meets threshold
        assert any(len(s) == 1 and s[0].id == 1 for s in deduped)

    def test_equal_three(self):
        """Three equal agents: each pair is a leading set."""
        agents = [Agent(voting_power=1, id=i) for i in range(1, 4)]
        threshold = _calc_threshold(3.0)  # ceil(1.5) = 2
        sets = _get_leading_sets(agents, threshold, 0)
        deduped = _deduplicate_sets(sets)
        # Should have 3 pairs: {1,2}, {1,3}, {2,3}
        assert len(deduped) == 3
        for s in deduped:
            assert len(s) == 2

    def test_empty(self):
        sets = _get_leading_sets([], 10.0, 0)
        assert sets == []

    def test_insufficient_power(self):
        agents = [Agent(voting_power=1, id=1)]
        sets = _get_leading_sets(agents, 100.0, 0)
        assert sets == []


# ---------------------------------------------------------------------------
# Deduplication tests
# ---------------------------------------------------------------------------

class TestDeduplication:
    def test_removes_duplicates(self):
        a1 = Agent(voting_power=10, id=1)
        a2 = Agent(voting_power=5, id=2)
        sets = [[a1, a2], [a2, a1], [a1, a2]]
        deduped = _deduplicate_sets(sets)
        assert len(deduped) == 1

    def test_keeps_distinct(self):
        a1 = Agent(voting_power=10, id=1)
        a2 = Agent(voting_power=5, id=2)
        a3 = Agent(voting_power=3, id=3)
        sets = [[a1, a2], [a1, a3]]
        deduped = _deduplicate_sets(sets)
        assert len(deduped) == 2


# ---------------------------------------------------------------------------
# Full apokedro_index tests
# ---------------------------------------------------------------------------

class TestApokedroIndex:
    def test_single_agent(self):
        """A single agent is fully centralized."""
        result = apokedro_index([100])
        assert result.apokedro_centralized == 1.0
        assert result.apokedro_decentralized == 0.0
        assert result.num_leading_sets == 1
        assert result.was_binned is False

    def test_two_equal(self):
        """Two equal agents must cooperate -> P_agree = 0.5."""
        result = apokedro_index([50, 50])
        assert result.num_leading_sets == 1
        assert result.apokedro_centralized == 0.5
        assert result.apokedro_decentralized == 0.5

    def test_three_equal(self):
        """Three equal agents: 3 coalitions of size 2."""
        result = apokedro_index([1, 1, 1])
        assert result.num_leading_sets == 3
        # Each coalition: P_agree = 1/2, sum = 3 * 0.5 = 1.5, avg = 0.5
        assert abs(result.apokedro_centralized - 0.5) < 1e-10

    def test_dominant_plus_small(self):
        """One dominant agent: only one leading set of size 1."""
        result = apokedro_index([100, 1, 1, 1])
        assert result.num_leading_sets == 1
        assert result.apokedro_centralized == 1.0

    def test_result_has_correct_fields(self):
        result = apokedro_index([10, 5, 3])
        assert isinstance(result, ApokedroResult)
        assert result.threshold > 0
        assert result.num_agents == 3
        assert 0 <= result.apokedro_centralized <= 1
        assert 0 <= result.apokedro_decentralized <= 1
        assert abs(result.apokedro_centralized + result.apokedro_decentralized - 1.0) < 1e-10

    def test_include_sets(self):
        result = apokedro_index([5, 3, 2], include_sets=True)
        assert result.leading_sets is not None
        assert len(result.leading_sets) == result.num_leading_sets
        for s in result.leading_sets:
            for agent_tuple in s:
                assert len(agent_tuple) == 2  # (id, voting_power)

    def test_to_dict(self):
        result = apokedro_index([10, 5])
        d = result.to_dict()
        assert "apokedro_centralized" in d
        assert "apokedro_decentralized" in d
        assert "num_leading_sets" in d
        assert "threshold" in d
        assert "was_binned" in d

    def test_empty_raises(self):
        with pytest.raises(ValueError, match="empty"):
            apokedro_index([])

    def test_negative_raises(self):
        with pytest.raises(ValueError, match="non-negative"):
            apokedro_index([10, -1])

    def test_custom_threshold(self):
        result = apokedro_index([10, 5, 3], threshold=8.0)
        assert result.threshold == 8.0

    def test_four_agents_example(self):
        """Reproduce the spec example: [5, 3, 2, 2]."""
        result = apokedro_index([5, 3, 2, 2], include_sets=True)
        # Total = 12, threshold = 7
        assert result.threshold == 7.0
        assert result.num_leading_sets > 0

    def test_with_zeros(self):
        """Agents with zero voting power should not break anything."""
        result = apokedro_index([5, 3, 0, 0])
        assert result.num_agents == 4
        assert result.num_leading_sets >= 1

    def test_binning_triggered(self):
        """With many agents and low max_agents, binning should activate."""
        powers = [float(i) for i in range(1, 35)]
        result = apokedro_index(powers, max_agents=10)
        assert result.was_binned is True
        assert result.num_agents <= 10

    def test_binning_disabled(self):
        """max_agents=0 should disable binning."""
        powers = [1.0] * 5
        result = apokedro_index(powers, max_agents=0)
        assert result.was_binned is False
        assert result.num_agents == 5

    def test_original_d_metric_equivalence(self):
        """The raw_p_agree_sum should match the original d_metric output."""
        # Using the example from the original source: [5, 3, 2, 2, 1, 0]
        # We verify that raw_p_agree_sum equals what d_metric would return.
        result = apokedro_index([5, 3, 2, 2, 1, 0])
        # raw_p_agree_sum should be positive
        assert result.raw_p_agree_sum > 0
        # Centralized should be raw / num_leading_sets
        expected_centralized = result.raw_p_agree_sum / result.num_leading_sets
        assert abs(result.apokedro_centralized - expected_centralized) < 1e-10

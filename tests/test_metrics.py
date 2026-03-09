"""Unit tests for decentralization metrics."""

import math

import pytest

from apokedro.metrics import (
    compute_all_metrics,
    gini_coefficient,
    hhi,
    nakamoto_coefficient,
    shannon_entropy,
)


# ---------------------------------------------------------------------------
# Gini coefficient
# ---------------------------------------------------------------------------

class TestGini:
    def test_perfect_equality(self):
        g = gini_coefficient([10, 10, 10, 10])
        assert abs(g) < 1e-10

    def test_maximal_inequality_two(self):
        # One agent has everything
        g = gini_coefficient([0.0001, 9999.9999])
        assert g > 0.49

    def test_moderate(self):
        g = gini_coefficient([1, 2, 3, 4, 5])
        assert 0 < g < 1

    def test_empty_raises(self):
        with pytest.raises(ValueError):
            gini_coefficient([])

    def test_all_zeros_raises(self):
        with pytest.raises(ValueError):
            gini_coefficient([0, 0, 0])


# ---------------------------------------------------------------------------
# Nakamoto coefficient
# ---------------------------------------------------------------------------

class TestNakamoto:
    def test_equal_distribution(self):
        # 4 equal agents: need 3 to exceed 50%
        nk = nakamoto_coefficient([25, 25, 25, 25])
        assert nk == 3

    def test_single_dominant(self):
        nk = nakamoto_coefficient([100, 1, 1, 1])
        assert nk == 1

    def test_two_dominant(self):
        nk = nakamoto_coefficient([40, 40, 10, 10])
        assert nk == 2

    def test_empty_raises(self):
        with pytest.raises(ValueError):
            nakamoto_coefficient([])

    def test_all_zeros_raises(self):
        with pytest.raises(ValueError):
            nakamoto_coefficient([0, 0])


# ---------------------------------------------------------------------------
# HHI
# ---------------------------------------------------------------------------

class TestHHI:
    def test_monopoly(self):
        h = hhi([100])
        assert abs(h - 1.0) < 1e-10

    def test_equal_four(self):
        h = hhi([25, 25, 25, 25])
        assert abs(h - 0.25) < 1e-10

    def test_empty_raises(self):
        with pytest.raises(ValueError):
            hhi([])

    def test_all_zeros_raises(self):
        with pytest.raises(ValueError):
            hhi([0, 0])


# ---------------------------------------------------------------------------
# Shannon entropy
# ---------------------------------------------------------------------------

class TestShannonEntropy:
    def test_single_agent(self):
        # Only one agent: p=1, entropy = 0
        e = shannon_entropy([100])
        assert abs(e) < 1e-10

    def test_equal_two(self):
        # Two equal: entropy = ln(2)
        e = shannon_entropy([50, 50])
        assert abs(e - math.log(2)) < 1e-10

    def test_equal_n(self):
        # N equal agents: entropy = ln(N)
        n = 10
        e = shannon_entropy([1] * n)
        assert abs(e - math.log(n)) < 1e-10

    def test_empty_raises(self):
        with pytest.raises(ValueError):
            shannon_entropy([])

    def test_all_zeros_raises(self):
        with pytest.raises(ValueError):
            shannon_entropy([0, 0])


# ---------------------------------------------------------------------------
# compute_all_metrics
# ---------------------------------------------------------------------------

class TestComputeAllMetrics:
    def test_returns_all_fields(self):
        m = compute_all_metrics([10, 20, 30, 40])
        assert 0 <= m.gini <= 1
        assert m.nakamoto >= 1
        assert 0 < m.hhi <= 1
        assert m.entropy >= 0
        assert 0 <= m.normalized_entropy <= 1.001  # allow float imprecision

    def test_to_dict(self):
        m = compute_all_metrics([1, 2, 3])
        d = m.to_dict()
        for key in ("gini", "nakamoto", "hhi", "entropy", "normalized_entropy"):
            assert key in d

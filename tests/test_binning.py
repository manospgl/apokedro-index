"""Unit tests for histogram binning."""

import pytest

from apokedro.binning import bin_medians


class TestBinMedians:
    def test_basic(self):
        data = [1, 2, 3, 4, 5, 6, 7, 8, 9, 10]
        result = bin_medians(data, num_bins=5)
        assert len(result) <= 5
        assert all(isinstance(v, float) for v in result)

    def test_compression(self):
        """Result should have at most num_bins entries."""
        data = list(range(1, 101))
        result = bin_medians(data, num_bins=10)
        assert len(result) <= 10

    def test_single_bin(self):
        data = [5, 5, 5]
        result = bin_medians(data, num_bins=1)
        assert len(result) == 1
        assert result[0] == 5.0

    def test_preserves_rough_distribution(self):
        """Medians should roughly capture the shape of the distribution."""
        # Use a spread-out distribution so multiple bins are populated
        data = list(range(1, 101))  # 1 to 100
        result = bin_medians(data, num_bins=10)
        assert min(result) < 15
        assert max(result) > 85

    def test_empty_raises(self):
        with pytest.raises(ValueError):
            bin_medians([], num_bins=5)

    def test_invalid_bins_raises(self):
        with pytest.raises(ValueError):
            bin_medians([1, 2, 3], num_bins=0)

    def test_more_bins_than_data(self):
        """When num_bins > len(data), some bins will be empty."""
        data = [1.0, 10.0, 20.0]
        result = bin_medians(data, num_bins=20)
        assert 1 <= len(result) <= 20

    def test_all_same_value(self):
        data = [42.0] * 100
        result = bin_medians(data, num_bins=10)
        assert len(result) >= 1
        assert all(abs(v - 42.0) < 1e-10 for v in result)

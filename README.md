# Apokedro Decentralization Index

[![License: Non-Commercial](https://img.shields.io/badge/License-Non--Commercial-red.svg)](LICENSE)
[![Python 3.9+](https://img.shields.io/badge/python-3.9%2B-blue.svg)](https://www.python.org/downloads/)

A game-theoretic measure of governance decentralization for DAOs, blockchains, and any weighted-voting system.

The **Apokedro Index** finds all *minimal winning coalitions* (leading sets) in a weighted-voting game, computes Nash equilibrium agreement probabilities for each, and aggregates them into a single decentralization score between 0 and 1.

Developed as part of the *Decentralization Degree Measurement Framework (DDMF)* in [Papangelou (2025)](#citation).

---

## Installation

```bash
pip install apokedro-index
```

Or install from source:

```bash
git clone https://github.com/manospgl/apokedro-index.git
cd apokedro-index
pip install .
```

For development (includes pytest):

```bash
pip install -e ".[dev]"
```

## Quick Start

### Python API

```python
from apokedro import apokedro_index, compute_all_metrics

# Compute the Apokedro Index
result = apokedro_index([100, 50, 30, 20])

print(result.apokedro_decentralized)  # 0.0 = fully centralized, 1.0 = fully decentralized
print(result.apokedro_centralized)    # 1 - decentralized
print(result.num_leading_sets)        # number of minimal winning coalitions
print(result.threshold)               # majority threshold used

# Get all standard metrics too
metrics = compute_all_metrics([100, 50, 30, 20])
print(metrics.gini)       # Gini coefficient
print(metrics.nakamoto)   # Nakamoto coefficient
print(metrics.hhi)        # Herfindahl-Hirschman Index
print(metrics.entropy)    # Shannon entropy (nats)
```

### Command Line

```bash
# Inline values
apokedro 100 50 30 20

# From a CSV file
apokedro --input voting_powers.csv

# From a CSV with a named column
apokedro --input data.csv --column stake

# JSON on stdin
echo '[100, 50, 30, 20]' | apokedro --stdin

# Include all metrics
apokedro --all-metrics 100 50 30 20

# Show leading sets
apokedro --include-sets 100 50 30 20

# Run as module
python -m apokedro 100 50 30 20
```

Output is JSON:

```json
{
  "apokedro_centralized": 0.625,
  "apokedro_decentralized": 0.375,
  "raw_p_agree_sum": 2.5,
  "num_leading_sets": 4,
  "threshold": 101.0,
  "num_agents": 4,
  "was_binned": false
}
```

## How It Works

### Mathematical Definition

Given a set of *n* agents with voting powers *v_1, v_2, ..., v_n*:

1. **Threshold**: Compute the majority threshold *T*:

   - If *V/2* is an integer: *T = V/2 + 1*
   - Otherwise: *T = ceil(V/2)*

   where *V = sum of all voting powers*.

2. **Leading sets**: Find all *minimal winning coalitions* -- subsets *S* where:

   - *sum(v_i for i in S) >= T*
   - Removing any single member drops the sum below *T*

3. **Agreement probability**: For each leading set of size *k*:

   *P_agree(S) = 1 / 2^(k-1)*

   This is the Nash equilibrium probability that all members simultaneously agree.

4. **Apokedro Index**:

   *Apokedro_centralized = (1/|L|) * sum(P_agree(S) for S in L)*

   *Apokedro_decentralized = 1 - Apokedro_centralized*

   where *L* is the set of all unique leading sets.

### Interpretation

| Apokedro_decentralized | Interpretation |
|------------------------|----------------|
| 0.0 | Fully centralized (single dictator) |
| 0.5 | Moderate decentralization |
| close to 1.0 | Highly decentralized |

### Histogram Binning

For large populations (default: > 28 agents), the combinatorial search becomes expensive. The package automatically compresses the distribution using histogram-median binning:

1. Divide values into equal-width bins
2. Replace each non-empty bin with its median
3. Run the Apokedro algorithm on the compressed distribution

Control this with `max_agents` (set to 0 to disable).

## Additional Metrics

The package also computes standard decentralization metrics:

| Metric | Description | Range |
|--------|-------------|-------|
| **Gini coefficient** | Inequality of distribution | 0 (equal) to 1 (unequal) |
| **Nakamoto coefficient** | Min. entities controlling >50% | 1 to n |
| **HHI** | Herfindahl-Hirschman concentration | 1/n (equal) to 1 (monopoly) |
| **Shannon entropy** | Information-theoretic diversity | 0 to ln(n) |

## API Reference

### `apokedro_index(voting_powers, *, max_agents=28, threshold=None, include_sets=False)`

Compute the Apokedro Decentralization Index.

**Parameters:**
- `voting_powers` (Sequence[float]): Non-negative voting power values.
- `max_agents` (int): Max agents before binning. 0 = disable. Default: 28.
- `threshold` (float | None): Override auto threshold.
- `include_sets` (bool): Include leading sets in output.

**Returns:** `ApokedroResult` with fields:
- `apokedro_centralized` (float)
- `apokedro_decentralized` (float)
- `raw_p_agree_sum` (float)
- `num_leading_sets` (int)
- `threshold` (float)
- `num_agents` (int)
- `was_binned` (bool)
- `leading_sets` (list | None)

### `compute_all_metrics(values)`

Compute Gini, Nakamoto, HHI, and Shannon entropy.

**Returns:** `MetricsResult` with fields: `gini`, `nakamoto`, `hhi`, `entropy`, `normalized_entropy`.

### `bin_medians(data, num_bins=22)`

Compress a distribution via histogram-median binning.

**Returns:** List of median values (length <= num_bins).

## Testing

```bash
pip install -e ".[dev]"
pytest
```

## Citation

If you use the Apokedro Index in your research, please cite:

```bibtex
@article{papangelou2025apokedro,
  title     = {Apokedro: A Decentralization Index for {DAOs} and Beyond},
  author    = {Papangelou, Stamatis and Christodoulou, Klitos and Inglezakis, Antonios},
  journal   = {Blockchains},
  volume    = {3},
  number    = {1},
  pages     = {4},
  year      = {2025},
  publisher = {MDPI},
  doi       = {10.3390/blockchains3010004}
}
```

**Paper**: Papangelou, S., Christodoulou, K., & Inglezakis, A. (2025). Apokedro: A Decentralization Index for DAOs and Beyond. *Blockchains*, 3(1), 4. https://doi.org/10.3390/blockchains3010004

## License

**Non-Commercial Use Only.** Copyright (c) 2024 Stamatis Manos Papangelou.

This software is free for personal, academic, and non-commercial research use. Commercial use requires a separate licence — contact stpapangelou@gmail.com.

See [LICENSE](LICENSE) for full terms.

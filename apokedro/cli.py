"""Command-line interface for the Apokedro Decentralization Index.

Usage examples::

    # Inline values
    apokedro 100 50 30 20

    # From a CSV file (column of voting powers)
    apokedro --input data.csv

    # From a CSV with a named column
    apokedro --input data.csv --column voting_power

    # JSON on stdin
    echo '[100, 50, 30, 20]' | apokedro --stdin

    # All metrics
    apokedro --all-metrics 100 50 30 20

    # Custom options
    apokedro --max-agents 20 --threshold 500 100 50 30 20
"""

from __future__ import annotations

import argparse
import csv
import json
import sys
from typing import List, Optional


def _parse_csv(path: str, column: Optional[str] = None) -> List[float]:
    """Read voting powers from a CSV file.

    If *column* is given, read that column by header name.  Otherwise,
    read the first column (or the only column) as floats.
    """
    values: List[float] = []
    with open(path, newline="") as f:
        reader_list = list(csv.reader(f))

    if len(reader_list) == 0:
        return values

    # Determine if first row is a header: if a column name is specified,
    # look for it; otherwise try to parse the first cell as a float.
    first_row = reader_list[0]
    has_header = False
    col_idx = 0

    if column is not None:
        # User specified a column name -- first row must be header
        if column in first_row:
            has_header = True
            col_idx = first_row.index(column)
        else:
            raise ValueError(
                f"Column '{column}' not found in CSV header: {first_row}"
            )
    else:
        # Check if the first cell looks like a number
        try:
            float(first_row[0])
        except (ValueError, IndexError):
            has_header = True

    start = 1 if has_header else 0
    for row in reader_list[start:]:
        if len(row) > col_idx:
            values.append(float(row[col_idx]))

    return values


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="apokedro",
        description=(
            "Compute the Apokedro Decentralization Index and related "
            "metrics from a voting-power distribution."
        ),
    )

    parser.add_argument(
        "values",
        nargs="*",
        type=float,
        help="Voting power values (inline, space-separated).",
    )
    parser.add_argument(
        "--input", "-i",
        metavar="FILE",
        help="Path to a CSV file containing voting power values.",
    )
    parser.add_argument(
        "--column", "-c",
        metavar="NAME",
        help="Column name in the CSV to use (default: first column).",
    )
    parser.add_argument(
        "--stdin",
        action="store_true",
        help="Read a JSON array of values from stdin.",
    )
    parser.add_argument(
        "--max-agents",
        type=int,
        default=28,
        metavar="N",
        help="Maximum agents before histogram binning (default: 28, 0 = disable).",
    )
    parser.add_argument(
        "--threshold",
        type=float,
        default=None,
        metavar="T",
        help="Override the automatically computed majority threshold.",
    )
    parser.add_argument(
        "--all-metrics",
        action="store_true",
        help="Also compute Gini, Nakamoto, HHI, and Shannon entropy.",
    )
    parser.add_argument(
        "--include-sets",
        action="store_true",
        help="Include the full list of leading sets in the output.",
    )
    parser.add_argument(
        "--pretty",
        action="store_true",
        default=True,
        help="Pretty-print JSON output (default: True).",
    )
    parser.add_argument(
        "--compact",
        action="store_true",
        help="Compact JSON output (one line).",
    )

    return parser


def main(argv: Optional[List[str]] = None) -> None:
    """CLI entry point."""
    parser = _build_parser()
    args = parser.parse_args(argv)

    # --- Collect voting powers ---
    powers: List[float] = []

    if args.stdin:
        raw = sys.stdin.read().strip()
        powers = [float(v) for v in json.loads(raw)]
    elif args.input:
        powers = _parse_csv(args.input, args.column)
    elif args.values:
        powers = args.values
    else:
        parser.print_help()
        sys.exit(1)

    if len(powers) == 0:
        print("Error: no voting power values provided.", file=sys.stderr)
        sys.exit(1)

    # --- Compute Apokedro ---
    from apokedro.index import apokedro_index

    result = apokedro_index(
        powers,
        max_agents=args.max_agents,
        threshold=args.threshold,
        include_sets=args.include_sets,
    )
    output = result.to_dict()

    # --- Optionally compute other metrics ---
    if args.all_metrics:
        from apokedro.metrics import compute_all_metrics
        metrics = compute_all_metrics(powers)
        output["metrics"] = metrics.to_dict()

    # --- Output ---
    indent = None if args.compact else 2
    print(json.dumps(output, indent=indent))


if __name__ == "__main__":
    main()

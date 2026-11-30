"""Command-line interface for the decision benchmark."""

import argparse
import sys
from pathlib import Path

from decision_benchmark.integrity import verify_scenario_manifest
from decision_benchmark.scenario_loader import load_scenarios


PROJECT_ROOT = Path(__file__).resolve().parents[2]
DEFAULT_SCENARIOS = PROJECT_ROOT / "benchmark" / "scenarios"
DEFAULT_MANIFEST = (
    PROJECT_ROOT / "benchmark" / "schemas" / "scenario_manifest.json"
)


def build_parser() -> argparse.ArgumentParser:
    """Build the command-line argument parser."""

    parser = argparse.ArgumentParser(
        prog="decision-benchmark",
        description="Manage and validate the financial decision benchmark.",
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    list_parser = subparsers.add_parser(
        "list-scenarios",
        help="List available benchmark scenarios.",
    )
    list_parser.add_argument(
        "--scenarios",
        type=Path,
        default=DEFAULT_SCENARIOS,
        help="Scenario directory.",
    )

    verify_parser = subparsers.add_parser(
        "verify-manifest",
        help="Verify scenario files against the SHA-256 manifest.",
    )
    verify_parser.add_argument(
        "--scenarios",
        type=Path,
        default=DEFAULT_SCENARIOS,
        help="Scenario directory.",
    )
    verify_parser.add_argument(
        "--manifest",
        type=Path,
        default=DEFAULT_MANIFEST,
        help="Path to the SHA-256 manifest.",
    )

    return parser


def main(argv: list[str] | None = None) -> int:
    """Run the command-line interface."""

    parser = build_parser()
    args = parser.parse_args(argv)

    try:
        if args.command == "list-scenarios":
            scenarios = load_scenarios(args.scenarios)

            for scenario in scenarios:
                print(
                    f"{scenario.scenario_id} | "
                    f"{scenario.category.value} | "
                    f"{scenario.difficulty.value}"
                )

            print(f"\nTotal scenarios: {len(scenarios)}")
            return 0

        if args.command == "verify-manifest":
            verify_scenario_manifest(args.scenarios, args.manifest)
            print("Scenario manifest verification: PASSED")
            return 0

    except (FileNotFoundError, NotADirectoryError, ValueError, OSError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1

    parser.error("Unknown command.")
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
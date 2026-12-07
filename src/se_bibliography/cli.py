"""Command-line entry point."""

import argparse
import json
import os
from pathlib import Path
import sys

from se_bibliography.generation import COMMANDS, generate
from se_bibliography.readers.bibtex import read_bibtex
from se_bibliography.validation.bibliography import validate


def main(argv: list[str] | None = None) -> int:
    """Parse command-line arguments and execute the corresponding command."""
    parser = argparse.ArgumentParser(
        prog="se-bibliography",
        description="Explore bibliographic structure without changing the source corpus.",
    )
    parser.add_argument("command", choices=("validate", *COMMANDS, "build"))
    parser.add_argument("--input", type=Path, default=Path("references-curated.bib"))
    parser.add_argument("--output-dir", type=Path, default=Path("docs"))
    parser.add_argument(
        "--public-base-url",
        default="",
        help="Published documentation root for hosted visualization links.",
    )
    parser.add_argument(
        "--top",
        type=int,
        default=20,
        help="Maximum labels in frequency charts and per matrix axis.",
    )
    selection = parser.add_mutually_exclusive_group()

    selection.add_argument(
        "--prefix",
        help="Select one supplied keyword prefix.",
    )

    selection.add_argument(
        "--cross-prefix",
        nargs=2,
        metavar=("LEFT", "RIGHT"),
        help="Select cross-prefix keyword links.",
    )

    selection.add_argument(
        "--each-prefix",
        action="store_true",
        help="Generate networks for every discovered prefix and prefix pair.",
    )

    selection.add_argument(
        "--by-prefix",
        action="store_true",
        help="Alias for dimensions when used with keywords.",
    )

    parser.add_argument(
        "--min-occurrence",
        type=int,
        default=1,
        help="Minimum records per network node.",
    )

    parser.add_argument(
        "--min-cooccurrence",
        type=int,
        default=1,
        help="Minimum records per network edge.",
    )

    parser.add_argument("--commit", default=os.getenv("GITHUB_SHA", ""))
    args = parser.parse_args(argv)
    if args.top < 1:
        parser.error("--top must be positive")

    if args.min_occurrence < 1 or args.min_cooccurrence < 1:
        parser.error("Network thresholds must be positive")

    if args.by_prefix and args.command != "keywords":
        parser.error("--by-prefix requires keywords")

    if args.prefix is not None and args.command not in {
        "keywords",
        "networks",
    }:
        parser.error("--prefix requires keywords or networks")

    if args.command != "networks" and (
        args.cross_prefix is not None
        or args.each_prefix
        or args.min_occurrence != 1
        or args.min_cooccurrence != 1
    ):
        parser.error("Network filters require networks")

    cross = (args.cross_prefix[0], args.cross_prefix[1]) if args.cross_prefix else None

    command = "dimensions" if args.by_prefix else args.command

    try:
        corpus = read_bibtex(args.input, args.commit)
        errors = validate(corpus.records)
        if errors:
            print("\n".join(errors), file=sys.stderr)
            return 1
        if args.command == "validate":
            print(
                json.dumps(
                    {
                        "records": len(corpus.records),
                        "sha256": corpus.sha256,
                        "status": "structural checks passed",
                    }
                )
            )
        else:
            generate(
                corpus,
                args.output_dir,
                command,
                args.public_base_url,
                args.top,
                prefix=args.prefix,
                cross_prefix=cross,
                min_occurrence=args.min_occurrence,
                min_cooccurrence=args.min_cooccurrence,
                each_prefix=args.each_prefix,
            )

            print(
                f"Generated {command} from "
                f"{len(corpus.records)} records in {args.output_dir}"
            )
        return 0
    except (OSError, ValueError) as exc:
        print(f"se-bibliography: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())

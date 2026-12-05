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
        help="Maximum labels in author and keyword charts.",
    )
    parser.add_argument("--commit", default=os.getenv("GITHUB_SHA", ""))
    args = parser.parse_args(argv)
    if args.top < 1:
        parser.error("--top must be positive")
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
                corpus, args.output_dir, args.command, args.public_base_url, args.top
            )
            print(
                f"Generated {args.command} from {len(corpus.records)} records in {args.output_dir}"
            )
        return 0
    except (OSError, ValueError) as exc:
        print(f"se-bibliography: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())

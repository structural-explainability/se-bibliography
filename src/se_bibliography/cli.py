"""Command-line entry point."""

import argparse
import json
import os
from pathlib import Path
import subprocess
import sys

from se_bibliography.generation import COMMANDS, generate
from se_bibliography.models import Corpus
from se_bibliography.readers.bibtex import read_bibtex
from se_bibliography.validation.bibliography import validate
from se_bibliography.validation.links import link_errors, markdown_files


def main(argv: list[str] | None = None) -> int:
    """Parse command-line arguments and execute the corresponding command."""
    parser = argparse.ArgumentParser(
        prog="se-bibliography",
        description="Explore bibliographic structure without changing the source corpus.",
    )
    parser.add_argument("command", choices=("validate", *COMMANDS, "build", "check"))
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

    parser.add_argument(
        "--skip-site",
        action="store_true",
        help="With check, skip the documentation site build.",
    )

    parser.add_argument("--commit", default=os.getenv("GITHUB_SHA", ""))
    args = parser.parse_args(argv)
    if args.top < 1:
        parser.error("--top must be positive")

    if args.min_occurrence < 1 or args.min_cooccurrence < 1:
        parser.error("Network thresholds must be positive")

    if args.skip_site and args.command != "check":
        parser.error("--skip-site requires check")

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
        if args.command == "check":
            return run_check(corpus, args)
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


def run_check(corpus: Corpus, args: argparse.Namespace) -> int:
    """Validate, build, check relative links and build the site before a push.

    WHY: Find the problems CI would find, locally and in seconds.
    """
    print(f"1/4 validate: {len(corpus.records)} records passed structural checks")

    generate(corpus, args.output_dir, "build", args.public_base_url, args.top)
    print(f"2/4 build: generated views in {args.output_dir}")

    files = markdown_files(args.output_dir, Path.cwd())
    errors = link_errors(files)
    if errors:
        print("\n".join(errors), file=sys.stderr)
        print(f"3/4 links: {len(errors)} missing relative targets", file=sys.stderr)
        return 1
    print(f"3/4 links: relative links resolve in {len(files)} Markdown files")

    if args.skip_site:
        print("4/4 site: skipped (--skip-site)")
    elif not Path("zensical.toml").is_file():
        print("4/4 site: skipped (no zensical.toml)")
    else:
        # WHY: The site builder belongs to the repository environment,
        #      not to this tool, so run it through the repository's uv project.
        sys.stdout.flush()  # WHY: Keep step output in order with the subprocess.
        try:
            result = subprocess.run(
                ["uv", "run", "python", "-m", "zensical", "build"],
                check=False,
            )
        except FileNotFoundError:
            print(
                "4/4 site: uv not found; install uv or use --skip-site", file=sys.stderr
            )
            return 1
        if result.returncode != 0:
            print("4/4 site: documentation build failed", file=sys.stderr)
            return 1
        print("4/4 site: documentation build passed")

    print("Check passed. Review changes, then commit and push.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

"""Command-line entry point."""

import argparse
from collections.abc import Callable
from importlib.metadata import PackageNotFoundError, version
import json
import os
from pathlib import Path
import subprocess
import sys
import time

from se_bibliography.analysis.sections import group_sections
from se_bibliography.generation import COMMANDS, generate
from se_bibliography.locate import defaults, docs_root, locate
from se_bibliography.models import Corpus
from se_bibliography.outputs import generated_files, remove
from se_bibliography.readers.bibtex import read_bibtex
from se_bibliography.scaffold import init
from se_bibliography.validation.bibliography import (
    VOCABULARY_FILE,
    Issue,
    check,
    read_vocabulary,
    summary,
)
from se_bibliography.validation.links import link_errors, markdown_files

CHOICES = ("validate", *COMMANDS, "build", "check", "init")

# WHY: 1 is errors and 2 is argparse usage errors; strict warnings get
#      their own code so CI can tell them apart.
EXIT_ERRORS = 1
EXIT_WARNINGS = 3


def tool_version() -> str:
    """The installed package version."""
    try:
        return version("se-bibliography")
    except PackageNotFoundError:
        return "unknown"


def epilog() -> str:
    """Help text that shows the packaged defaults."""
    config = defaults()
    order = "\n".join(
        f"  {i}. {entry['input']}" for i, entry in enumerate(config["search"], 1)
    )
    roots = ", then ".join(config["output"]["docs"])
    return (
        "Run without a command for a dry run: what would be read and\n"
        "written, records per section, and the commands. Nothing is written.\n\n"
        f"Without --input, the first match is used:\n{order}\n"
        f"Without --output-dir, views go under the docs root: {roots}.\n\n"
        "Exit codes: 0 ok, 1 errors, 2 usage, 3 warnings with --strict.\n"
        "Start a new bibliography: se-bibliography init"
    )


def build_parser() -> argparse.ArgumentParser:
    """The argument parser."""
    parser = argparse.ArgumentParser(
        prog="se-bibliography",
        description="Explore bibliographic structure without changing the source corpus.",
        epilog=epilog(),
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument(
        "--version", action="version", version=f"%(prog)s {tool_version()}"
    )
    parser.add_argument(
        "command",
        nargs="?",
        choices=CHOICES,
        help="Omit for a dry run: show what would be read and written.",
    )
    parser.add_argument(
        "--input",
        type=Path,
        help="BibTeX file. Default: first match in the packaged defaults.toml.",
    )
    parser.add_argument(
        "--output-dir",
        type=Path,
        help="Where views go. Default: under the docs root from defaults.toml.",
    )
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
    selection.add_argument("--prefix", help="Select one supplied keyword prefix.")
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
    parser.add_argument(
        "--offline",
        action="store_true",
        help="Local network views instead of embedded VOSviewer Online.",
    )
    parser.add_argument(
        "--strict",
        action="store_true",
        help="Exit 3 when there are warnings but no errors.",
    )
    parser.add_argument(
        "--json",
        action="store_true",
        help="With no command (dry run), print JSON instead of text.",
    )
    parser.add_argument(
        "--watch",
        action="store_true",
        help="Rebuild whenever the .bib or keyword file changes (Ctrl+C stops).",
    )
    parser.add_argument("--commit", default=os.getenv("GITHUB_SHA", ""))
    return parser


def main(argv: list[str] | None = None) -> int:
    """Parse command-line arguments and execute the corresponding command."""
    parser = build_parser()
    args = parser.parse_args(argv)
    if args.top < 1:
        parser.error("--top must be positive")
    if args.min_occurrence < 1 or args.min_cooccurrence < 1:
        parser.error("Network thresholds must be positive")
    if args.skip_site and args.command != "check":
        parser.error("--skip-site requires check")
    if args.by_prefix and args.command != "keywords":
        parser.error("--by-prefix requires keywords")
    if args.prefix is not None and args.command not in {"keywords", "networks"}:
        parser.error("--prefix requires keywords or networks")
    if args.command != "networks" and (
        args.cross_prefix is not None
        or args.each_prefix
        or args.min_occurrence != 1
        or args.min_cooccurrence != 1
    ):
        parser.error("Network filters require networks")
    if args.json and args.command is not None:
        parser.error("--json applies to the dry run (no command)")
    if args.watch and args.command in {None, "validate", "check", "init"}:
        parser.error("--watch requires a generating command, for example build")

    try:
        if args.command == "init":
            folder = args.input.parent if args.input else Path("bibliography")
            for path in init(folder):
                print(f"wrote {path.as_posix()}")
            print("Next: se-bibliography (dry run), then se-bibliography build")
            return 0

        rule = "--input"
        if args.input is None:
            found = locate(Path.cwd())
            args.input, rule = found.input, found.rule
            args.output_dir = args.output_dir or found.output_dir
        args.output_dir = args.output_dir or docs_root(
            Path.cwd(), defaults()["output"]["docs"]
        )
        vocabulary_path = args.input.parent / VOCABULARY_FILE

        def once() -> int:
            corpus = read_bibtex(args.input, args.commit)
            vocabulary = (
                read_vocabulary(vocabulary_path) if vocabulary_path.is_file() else None
            )
            issues = check(corpus, vocabulary)
            if args.command is None:
                return dry_run(corpus, args, rule, issues)
            return run(corpus, args, issues)

        if args.watch:
            return watch([args.input, vocabulary_path], once)
        return once()
    except (OSError, ValueError) as exc:
        print(f"se-bibliography: {exc}", file=sys.stderr)
        return EXIT_ERRORS


def report(issues: list[Issue], strict: bool) -> int:
    """Print issues and a summary line to stderr; return the exit code."""
    for issue in issues:
        print(issue, file=sys.stderr)
    if issues:
        print(f"validate: {summary(issues)}", file=sys.stderr)
    if any(i.level == "error" for i in issues):
        return EXIT_ERRORS
    if issues and strict:
        return EXIT_WARNINGS
    return 0


def run(corpus: Corpus, args: argparse.Namespace, issues: list[Issue]) -> int:
    """Run one command after validation."""
    status = report(issues, args.strict)
    if status == EXIT_ERRORS:
        return status
    if args.command == "check":
        return run_check(corpus, args) or status
    if args.command == "validate":
        print(
            json.dumps(
                {
                    "records": len(corpus.records),
                    "sha256": corpus.sha256,
                    "status": "structural checks passed",
                    "warnings": len(issues),
                }
            )
        )
        return status
    if args.command == "build":
        removed = build(corpus, args)
        if removed:
            print(f"Removed {removed} stale generated files")
    else:
        command = "dimensions" if args.by_prefix else args.command
        cross = (
            (args.cross_prefix[0], args.cross_prefix[1]) if args.cross_prefix else None
        )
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
            offline=args.offline,
        )
    print(
        f"Generated {args.command} from "
        f"{len(corpus.records)} records in {args.output_dir.as_posix()}"
    )
    return status


def build(corpus: Corpus, args: argparse.Namespace) -> int:
    """Remove earlier generated files, build, and count those not rewritten."""
    before = generated_files(args.output_dir)
    remove(before, args.output_dir)
    generate(
        corpus,
        args.output_dir,
        "build",
        args.public_base_url,
        args.top,
        offline=args.offline,
    )
    return sum(not p.exists() for p in before)


def dry_run(
    corpus: Corpus, args: argparse.Namespace, rule: str, issues: list[Issue]
) -> int:
    """Show what a command would read and write. Write nothing."""
    sections = {k: len(v) for k, v in group_sections(corpus.records).items()}
    errors = sum(i.level == "error" for i in issues)
    if args.json:
        print(
            json.dumps(
                {
                    "input": args.input.as_posix(),
                    "rule": rule,
                    "output_dir": args.output_dir.as_posix(),
                    "records": len(corpus.records),
                    "sections": sections,
                    "errors": errors,
                    "warnings": len(issues) - errors,
                    "commands": list(CHOICES),
                },
                ensure_ascii=False,
            )
        )
    else:
        print(f"input:    {args.input.as_posix()} (from {rule})")
        print(f"output:   {args.output_dir.as_posix()}")
        print(f"records:  {len(corpus.records)} in {len(sections)} sections")
        for name, count in sections.items():
            print(f"  {count:4}  {name}")
        print(f"checks:   {summary(issues)}")
        print(f"commands: {', '.join(CHOICES)}")
        print("Dry run: nothing written. Run with a command, for example build.")
        print("See se-bibliography --help for options.")
        for issue in issues:
            print(issue, file=sys.stderr)
    return EXIT_ERRORS if errors else 0


def watch(
    paths: list[Path],
    action: Callable[[], int],
    interval: float = 1.0,
    rounds: int | None = None,
) -> int:
    """Run action, then again whenever one of paths changes.

    WHY: Polling keeps this free of extra dependencies. rounds limits the
    loop for tests; None runs until Ctrl+C.
    """

    def stamp() -> tuple[int, ...]:
        return tuple(p.stat().st_mtime_ns if p.exists() else 0 for p in paths)

    seen = stamp()
    status = action()
    print("Watching for changes (Ctrl+C stops)...")
    try:
        while rounds is None or rounds > 0:
            time.sleep(interval)
            if rounds is not None:
                rounds -= 1
            current = stamp()
            if current != seen:
                seen = current
                try:
                    status = action()
                except (OSError, ValueError) as exc:
                    print(f"se-bibliography: {exc}", file=sys.stderr)
                    status = EXIT_ERRORS
    except KeyboardInterrupt:
        print("Stopped watching.")
    return status


def run_check(corpus: Corpus, args: argparse.Namespace) -> int:
    """Validate, build, check relative links and build the site before a push.

    WHY: Find the problems CI would find, locally and in seconds.
    """
    print(f"1/4 validate: {len(corpus.records)} records passed structural checks")

    build(corpus, args)
    print(f"2/4 build: generated views in {args.output_dir}")

    files = markdown_files(args.output_dir, Path.cwd())
    errors = link_errors(files)
    if errors:
        print("\n".join(errors), file=sys.stderr)
        print(f"3/4 links: {len(errors)} missing relative targets", file=sys.stderr)
        return EXIT_ERRORS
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
            return EXIT_ERRORS
        if result.returncode != 0:
            print("4/4 site: documentation build failed", file=sys.stderr)
            return EXIT_ERRORS
        print("4/4 site: documentation build passed")

    print("Check passed. Review changes, then commit and push.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

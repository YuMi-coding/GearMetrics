"""GearMetrics console entry point."""
import argparse
import shutil
import sys
from datetime import date, datetime, timezone
from importlib import import_module
from pathlib import Path

from . import __version__
from .collectors.hub import HubCollector
from .collectors.runner import Live, Replay, refresh
from .repository import BUNDLED, workspace
from .validation import validate

STUDIES = ("depreciation", "features", "robustness", "video", "substitution",
           "media", "crossbrand", "design", "panel")


def parser():
    cli = argparse.ArgumentParser(prog="gearmetrics", description=__doc__)
    cli.add_argument("--version", action="version", version=f"gearmetrics {__version__}")
    cli.add_argument("--workspace", type=Path, default=Path.cwd(), help="data and results parent")
    sub = cli.add_subparsers(dest="action", required=True)
    sub.add_parser("init", help="copy the frozen input tables into a new data directory")
    sub.add_parser("validate", help="check input schemas, keys and values")
    sub.add_parser("diagnose", help="audit snapshot coverage, collinearity and held-out errors")
    sub.add_parser("stability", help="compare held-out curves and bootstrap product-line errors")
    run = sub.add_parser("run", help="reproduce one study or all nine")
    run.add_argument("study", nargs="?", choices=("all", *STUDIES), default="all")
    collect = sub.add_parser("collect", help="preview a Hub refresh or commit with --write")
    source = collect.add_mutually_exclusive_group(required=True)
    source.add_argument("--live", action="store_true")
    source.add_argument("--html-dir", type=Path)
    collect.add_argument("--as-of", type=date.fromisoformat, help="replay date (YYYY-MM-DD)")
    collect.add_argument("--model")
    collect.add_argument("--write", action="store_true")
    return cli


def main(argv=None):
    args = parser().parse_args(argv)
    root = args.workspace.resolve()
    try:
        if args.action == "init":
            shutil.copytree(BUNDLED, root / "data")
            print(f"Initialized {root / 'data'}")
            return 0
        with workspace(root, custom=(root / "data").exists()) as ws:
            if args.action == "collect":
                if args.live and args.as_of:
                    raise ValueError("--as-of is for HTML replay only")
                if args.write and ws.data == BUNDLED:
                    raise ValueError("run init before writing")
                source = Live() if args.live else Replay(args.html_dir)
                today = args.as_of or datetime.now(timezone.utc).date()
                count = refresh(HubCollector(), source, today, args.model, args.write)
                print(f"{count} new observations " + ("committed" if args.write else "(dry run)"))
            else:
                count = validate()
                print(f"Validated {count} tables")
                if args.action in ("diagnose", "stability"):
                    import_module(f"gearmetrics.analysis.{args.action}").run()
                    print(f"Results: {ws.output}")
                if args.action == "run":
                    for name in STUDIES if args.study == "all" else [args.study]:
                        import_module(f"gearmetrics.analysis.{name}").run()
                    print(f"Results: {ws.output}")
        return 0
    except (OSError,ValueError,ArithmeticError) as exc:
        print(f"gearmetrics: {exc}", file=sys.stderr)
        return 1

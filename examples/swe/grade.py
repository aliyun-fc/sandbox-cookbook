"""Grade one patch in a fresh sandbox. No model request."""

import argparse
from pathlib import Path

from main import grade, instance_data, settings
from runtime import Invalid, load, require


def run():
    parser = argparse.ArgumentParser()
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--gold", action="store_true")
    mode.add_argument("--patch", type=Path)
    args = parser.parse_args()
    cfg = load()
    record = instance_data(cfg)
    patch = record["patch"] if args.gold else args.patch.read_text()
    require(grade(record, patch, settings(cfg)), "Unresolved")


if __name__ == "__main__":
    try:
        run()
    except Invalid as exc:
        raise SystemExit(str(exc)) from None
    except Exception as exc:  # noqa: BLE001 - never print raw SDK errors
        raise SystemExit("Grading stage failed: " + type(exc).__name__) from None

"""Standalone model stage, after a successful gold check."""

import argparse
from pathlib import Path

from main import instance_data, settings, solve, validate
from runtime import Invalid, load, require


def run():
    parser = argparse.ArgumentParser()
    parser.add_argument("--task", type=Path, default=Path("task.md"))
    args = parser.parse_args()
    cfg = load()
    cfg["USE_MODEL"] = "1"
    validate(cfg)
    record = instance_data(cfg)
    task = args.task.read_text().strip()
    require(
        task and task == record["problem_statement"].strip(),
        "Task does not match instance.json",
    )
    require(solve(cfg, record, settings(cfg)).strip(), "Empty patch")


if __name__ == "__main__":
    try:
        run()
    except Invalid as exc:
        raise SystemExit(str(exc)) from None
    except Exception as exc:  # noqa: BLE001 - never print raw SDK errors
        raise SystemExit("Agent stage failed: " + type(exc).__name__) from None

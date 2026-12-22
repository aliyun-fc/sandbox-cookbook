"""Verify the official fce2b-template-builder checkout and release artifact."""

import json
from pathlib import Path

from runtime import main, need, require

WORKFLOW = ".github/workflows/fce2b-landing.yml"
MARKER = "fce2b-ghcr-ok 1,234,567"


def validate(cfg):
    need(cfg, "BUILDER_DIR", "FCE2B_REGION")
    repo = Path(cfg["BUILDER_DIR"]).expanduser()
    for file in (
        "Dockerfile",
        "landing/run.py",
        "landing/regions.json",
        WORKFLOW,
        ".github/workflows/tag-image-release.yml",
    ):
        require((repo / file).is_file(), "Missing upstream file: " + file)
    regions = json.loads((repo / "landing/regions.json").read_text())
    require(cfg["FCE2B_REGION"] in regions, "Region absent from landing/regions.json")
    workflow = (repo / WORKFLOW).read_text()
    for setting in (
        "FCE2B_REGION",
        "FCE2B_API_KEY",
        "GHCR_TOKEN",
        "workflow_dispatch",
        "master",
        "landing-result",
    ):
        require(setting in workflow, "Check official workflow: " + setting)


def verify(data, region):
    require(data.get("region") == region, "Wrong release region")
    need(
        data,
        "template_id",
        "build_id",
        "sandbox_id",
        "commit",
        "source_image",
        "final_image",
    )
    for key in ("source_image", "final_image"):
        require(
            data[key].startswith("ghcr.io/") and data["commit"][:12] in data[key],
            "Image does not match commit",
        )
    require(
        MARKER in data.get("smoke_test_stdout", ""), "Dependency verification failed"
    )


def check():
    verify(
        dict.fromkeys(
            ("template_id", "build_id", "sandbox_id", "commit", "region"), "example"
        )
        | {
            "source_image": "ghcr.io/demo/app:source-sha-example",
            "final_image": "ghcr.io/demo/app:sha-example",
            "smoke_test_stdout": MARKER,
        },
        "example",
    )


def run(cfg):
    need(cfg, "LANDING_JSON")
    data = json.loads(Path(cfg["LANDING_JSON"]).expanduser().read_text())
    verify(data, cfg["FCE2B_REGION"])
    print(
        "template",
        data["template_id"],
        "build",
        data["build_id"],
        "sandbox",
        data["sandbox_id"],
    )
    print(MARKER)


if __name__ == "__main__":
    main(run, validate, check)

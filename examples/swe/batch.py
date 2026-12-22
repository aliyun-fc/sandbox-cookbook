"""Optional SWE-Gym batch path. Missing image mappings never trigger a fallback."""

import argparse
import json
import os
import subprocess
from pathlib import Path

import yaml
from main import settings, validate_bailian
from runtime import load, require


def prepare():
    index = {}
    for row in Path("swegym-images.tsv").read_text().splitlines():
        key, image, *_ = row.split("\t")
        index[key] = image
    directory = Path("dataset")
    directory.mkdir()
    count = 0
    with (directory / "train.jsonl").open("x") as out:
        for item in json.loads(Path("instances.json").read_text()):
            image = index.get(item["instance_id"])
            if not image:
                print("No mapping", item["instance_id"])
                continue
            require(
                image.startswith("fc-e2b-registry.cn-shanghai.cr.aliyuncs.com/"),
                "Unexpected image registry",
            )
            out.write(json.dumps(dict(item, image_name=image)) + "\n")
            count += 1
    require(count, "No matched instances")
    print("Resolved images", count)


def launch(workers):
    config = load()
    validate_bailian(config)
    opts = settings(config)
    overlay = yaml.safe_load(Path("demo.yaml").read_text())
    overlay["model"] = opts["model"]
    with Path("batch.yaml").open("x") as out:
        yaml.safe_dump(overlay, out)
    os.environ.update(
        OPENAI_API_KEY=config["DASHSCOPE_API_KEY"],
        HF_HUB_OFFLINE="1",
        HF_DATASETS_OFFLINE="1",
    )
    for line in Path("dataset/train.jsonl").read_text().splitlines():
        require(
            json.loads(line)["image_name"].startswith(
                "fc-e2b-registry.cn-shanghai.cr.aliyuncs.com/"
            ),
            "Invalid image mapping",
        )
    subprocess.run(
        [
            "mini-extra",
            "swebench",
            "--subset",
            "./dataset",
            "--split",
            "train",
            "-c",
            "swebench.yaml",
            "-c",
            "batch.yaml",
            "--workers",
            str(workers),
            "-o",
            "./results",
        ],
        check=True,
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--run", action="store_true")
    parser.add_argument("--workers", type=int, default=1)
    args = parser.parse_args()
    if args.run:
        launch(args.workers)
    else:
        prepare()

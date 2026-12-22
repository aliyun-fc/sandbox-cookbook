"""Reconstruct the documented single task from its public GitHub sources."""

import hashlib
import json
import re
import urllib.request
from pathlib import Path

REPO = "https://github.com/getmoto/moto"
BASE = "7f6c9cb1deafb280fe7fcc7551c38e397f11a706"
DIGEST = "18b70a9a84051fe91d6c049be091750645318ce1eb991f1c75929b661d312173"
FILE = "tests/test_dynamodb/test_dynamodb_update_expressions.py"


def fetch(path):
    with urllib.request.urlopen(REPO + path, timeout=30) as res:
        return res.read()


def prepare():
    page = fetch("/issues/7349").decode()
    raw = re.search(
        r"<script[^>]*application/ld\+json[^>]*>(.*?)</script>", page, re.DOTALL
    )
    if not raw:
        raise ValueError("GitHub markup changed. Supply instance.json instead.")
    issue = json.loads(raw[1])
    task = issue["headline"] + "\n\n" + issue["articleBody"]
    data = fetch("/pull/7365.diff")
    if hashlib.sha256(data).hexdigest() != DIGEST or "update_item" not in task:
        raise ValueError("Unexpected upstream revision")
    patch, boundary, test = data.decode().partition(f"diff --git a/{FILE} b/{FILE}")
    if not boundary or "test_update_item_add_float" not in test:
        raise ValueError("Missing upstream regression test")
    record = {
        "instance_id": "getmoto__moto-7365",
        "base_commit": BASE,
        "problem_statement": task,
        "test_patch": boundary + test,
        "patch": patch,
        "FAIL_TO_PASS": [FILE + "::test_update_item_add_float"],
        "PASS_TO_PASS": [
            FILE + "::test_update_different_map_elements_in_single_request"
        ],
    }
    with Path("instance.json").open("x") as out:
        json.dump([record], out)
    with Path("task.md").open("x") as out:
        out.write(task)
    print("Prepared", record["instance_id"])


if __name__ == "__main__":
    prepare()

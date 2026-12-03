"""Data-only verification against contracts from this trusted checkout."""
from __future__ import annotations
import argparse
import json
from fractions import Fraction
from pathlib import Path
import re
import sys

TRUSTED = Path(__file__).resolve().parents[1]
ID = re.compile(r"[a-z0-9][a-z0-9-]{0,79}")
MAX_BYTES = 65536


def require(ok, message):
    if not ok:
        raise ValueError(message)


def read_json(path, root):
    require(path.is_relative_to(root), "path outside checkout")
    for parent in (path, *path.parents):
        if parent == root:
            break
        require(not parent.is_symlink(), "symlink rejected")
    require(path.is_file() and path.stat().st_size <= MAX_BYTES, "missing or oversized JSON")
    def unique(pairs):
        d = {}
        for k, v in pairs:
            require(k not in d, "duplicate JSON key")
            d[k] = v
        return d
    data = json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=unique)
    require(type(data) is dict, "JSON object required")
    return data


def knapsack(contract, submission):
    require(set(submission) == {"schema_version", "claim_id", "submission_id", "capacity", "items"}, "unexpected or missing fields")
    capacity = submission["capacity"]
    items = submission["items"]
    require(type(capacity) is int and 1 <= capacity <= 100, "capacity out of range")
    require(type(items) is list and 1 <= len(items) <= 16, "item count out of range")
    for item in items:
        require(type(item) is dict and set(item) == {"weight", "value"}, "invalid item")
        require(all(type(v) is int and 1 <= v <= 200 for v in item.values()), "invalid weight/value")
    # Candidate input only. No reported metrics or candidate code are trusted.
    remaining, greedy = capacity, 0
    order = sorted(range(len(items)), key=lambda i: (-Fraction(items[i]["value"], items[i]["weight"]), i))
    for i in order:
        w, v = items[i]["weight"], items[i]["value"]
        if w <= remaining:
            remaining -= w
            greedy += v
    # Independent exact dynamic programming (integer arithmetic).
    dp = [0] * (capacity + 1)
    for item in items:
        w, v = item["weight"], item["value"]
        for c in range(capacity, w - 1, -1):
            dp[c] = max(dp[c], dp[c - w] + v)
    optimal = dp[capacity]
    return {"verified_counterexample": optimal > greedy, "greedy": greedy, "optimal": optimal, "gap": optimal - greedy}


PLUGINS = {"knapsack-v1": knapsack}


def verify(candidate, campaign, path):
    require(ID.fullmatch(campaign), "invalid campaign ID")
    submission = read_json(path, candidate)
    require(type(submission.get("schema_version")) is int and submission["schema_version"] == 1, "unsupported submission version")
    for key in ("claim_id", "submission_id"):
        require(type(submission.get(key)) is str and ID.fullmatch(submission[key]), f"invalid {key}")
    require(path.stem == submission["submission_id"], "submission filename mismatch")
    contract_path = TRUSTED / "campaigns" / campaign / "claims" / (submission["claim_id"] + ".json")
    contract = read_json(contract_path, TRUSTED)
    require(contract.get("claim_id") == submission["claim_id"] and contract.get("status") == "approved", "no locked approved contract")
    plugin = PLUGINS.get(contract.get("verifier"))
    require(plugin is not None, "unregistered verifier")
    return {"campaign": campaign, "submission": submission["submission_id"], "claim_id": submission["claim_id"], **plugin(contract, submission)}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--candidate", type=Path, default=TRUSTED)
    args = parser.parse_args()
    candidate = args.candidate.resolve()
    failed = False
    count = 0
    for path in sorted(candidate.glob("campaigns/*/submissions/*.json")):
        count += 1
        try:
            result = verify(candidate, path.parent.parent.name, path)
            failed |= not result["verified_counterexample"]
        except (ValueError, OSError, TypeError, RecursionError) as e:
            result = {"file": str(path.relative_to(candidate)), "error": str(e)}
            failed = True
        print(json.dumps(result, sort_keys=True))
    print(json.dumps({"checked": count, "passed": not failed and count > 0}))
    return int(failed or count == 0)


if __name__ == "__main__":
    sys.exit(main())

#!/usr/bin/env python3
"""Refresh the four public CEC notice feeds using only the standard library."""

import argparse
import csv
import io
import json
from pathlib import Path
import sys
from urllib.request import Request, urlopen


ROOT = Path(__file__).resolve().parents[1]
BASE_URL = "https://chinaexchangecirculars.com"
# CSV columns retain source spelling. Undocumented fields are retained as well.
FEEDS = {
    "notices": ("records", "id url exchange title published_date body_text official_url"),
    "announced-changes": (
        "changes",
        "exchange product contract field unit previous announced published_date "
        "effective_date effective_boundary status latest_parameter_date "
        "latest_parameter_value notice_url official_url qualification",
    ),
    "holiday-notices": (
        "records",
        "exchange year holiday kind published_date title_zh title_en url url_zh official_url mo_url",
    ),
    "change-dashboard": (
        "changes",
        "noticeId exchange title topic topicLabel publishedDate effective scope summary "
        "qualification reading noticeUrl officialUrl evidenceQuotes limitations id productKeys metrics",
    ),
}


# Top-level keys published per feed. Anything else in a public response is dropped.
# change-dashboard's public response also carries `products` (the per-contract
# current parameter table); that table is a CEC Pro export and never ships here.
KEEP_KEYS = {
    "change-dashboard": ("format", "builtAt", "window", "changes", "latestIds"),
}
FORBIDDEN_KEYS = {"products", "parameters", "currentParameters", "current_parameters"}


def assert_no_parameter_table(name, value, path=""):
    """Fail if any output still contains a current-parameter table."""
    if isinstance(value, dict):
        for key, child in value.items():
            if key in FORBIDDEN_KEYS:
                raise ValueError(f"{name}: parameter table key {path}/{key} must not be published")
            assert_no_parameter_table(name, child, f"{path}/{key}")
    elif isinstance(value, list):
        for child in value:
            assert_no_parameter_table(name, child, f"{path}[]")


def reject_constant(value):
    raise ValueError(f"Invalid JSON constant: {value}")


def unique_keys(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"Duplicate JSON key: {key}")
        result[key] = value
    return result


def encode_json(value, *, pretty=False):
    return json.dumps(
        value, ensure_ascii=False, allow_nan=False, sort_keys=True,
        indent=2 if pretty else None, separators=None if pretty else (",", ":"),
    )


def csv_bytes(rows, preferred):
    columns = preferred.split()
    columns += sorted({key for row in rows for key in row} - set(columns))
    out = io.StringIO(newline="")
    writer = csv.DictWriter(out, fieldnames=columns, lineterminator="\n")
    writer.writeheader()
    for row in rows:
        writer.writerow({
            key: encode_json(value) if isinstance(value, (dict, list, bool)) else value
            for key, value in row.items()
        })
    return out.getvalue().encode("utf-8")


def build_outputs(from_dir):
    outputs = {}
    # Finish reading and validating every feed before changing any output.
    contract = json.loads((ROOT / "openapi.json").read_text(encoding="utf-8"))
    for name, (collection, columns) in FEEDS.items():
        endpoint = f"/data/{name}.json"
        if endpoint not in contract["paths"]:
            raise ValueError(f"Endpoint absent from the bundled OpenAPI contract: {endpoint}")
        if from_dir is not None:
            raw = (from_dir / f"{name}.json").read_bytes()
        else:
            request = Request(BASE_URL + endpoint, headers={
                "Accept": "application/json",
                "User-Agent": "china-futures-exchange-notices/1.0",
            })
            # Non-2xx raises HTTPError (an OSError); non-JSON raises ValueError below.
            # Either way main() exits 1 before any file is written.
            with urlopen(request, timeout=60) as response:
                if response.status != 200:
                    raise ValueError(f"{name}: HTTP {response.status}")
                raw = response.read()
        data = json.loads(raw, parse_constant=reject_constant, object_pairs_hook=unique_keys)
        if not isinstance(data, dict) or not isinstance(data.get(collection), list):
            raise ValueError(f"{name}: expected an object with a {collection} array")
        if name in KEEP_KEYS:
            data = {key: data[key] for key in KEEP_KEYS[name] if key in data}
        assert_no_parameter_table(name, data)
        rows = data[collection]
        if any(not isinstance(row, dict) for row in rows):
            raise ValueError(f"{name}: expected object records")
        outputs[f"{name}.json"] = (encode_json(data, pretty=True) + "\n").encode("utf-8")
        outputs[f"{name}.csv"] = csv_bytes(rows, columns)
        print(f"{name}: {len(rows)} {collection}")
    return outputs


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--from-dir", type=Path, help="Read public JSON copies locally instead of HTTP")
    args = parser.parse_args()
    try:
        outputs = build_outputs(args.from_dir)
        directory = ROOT / "data"
        directory.mkdir(exist_ok=True)
        changed = 0
        for name, content in outputs.items():
            path = directory / name
            if path.exists() and path.read_bytes() == content:
                continue
            path.write_bytes(content)
            changed += 1
            print(f"Updated data/{name}")
        print(f"Updated {changed} file(s)." if changed else "No changes.")
        return 0
    except (OSError, ValueError, KeyError) as error:
        print(f"Update failed: {error}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())

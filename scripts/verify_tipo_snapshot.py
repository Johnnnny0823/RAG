"""Verify a published TIPO corpus snapshot against a local download cache."""

import argparse
import hashlib
import json
from pathlib import Path

from services.ingestion.import_issue import read_xml, validate_index_source
from services.ingestion.issue_index import parse_issue_index
from services.ingestion.issue_manifest import resolve_spec_urls


def verify_snapshot(snapshot: dict, cache: Path) -> int:
    validate_index_source(
        snapshot["index"]["source_url"], snapshot["issue"], grant=False
    )
    index = read_xml(cache / "index.xml")
    manifest = read_xml(cache / "index_all.xml")
    for name, data in (("index", index), ("manifest", manifest)):
        if hashlib.sha256(data).hexdigest() != snapshot[name]["sha256"]:
            raise ValueError(f"Checksum mismatch: {name}")
    records, issues = parse_issue_index(index, snapshot["limit"], snapshot["issue"])
    if issues or len(records) != snapshot["limit"]:
        raise ValueError("Snapshot archive index has an unexpected record range")
    urls = resolve_spec_urls(
        manifest,
        snapshot["manifest"]["source_url"],
        snapshot["issue"],
        {record.publication_no: record.application_no for record in records},
    )
    specs = snapshot["specifications"]
    if [spec["publication_no"] for spec in specs] != [
        record.publication_no for record in records
    ]:
        raise ValueError("Snapshot specification list differs from the official index")
    objects = cache / "objects" / "download-cache" / snapshot["manifest"]["sha256"]
    for spec in specs:
        number = spec["publication_no"]
        url = urls[number]
        key = hashlib.sha256(url.encode()).hexdigest()
        if spec["source_url"] != url or spec["cache_key"] != key:
            raise ValueError(f"Official locator mismatch: {number}")
        checksum = hashlib.sha256(read_xml(objects / key)).hexdigest()
        if checksum != spec["sha256"]:
            raise ValueError(f"Specification checksum mismatch: {number}")
    return len(specs)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("snapshot", type=Path)
    parser.add_argument("cache", type=Path)
    args = parser.parse_args()
    try:
        snapshot = json.loads(args.snapshot.read_text(encoding="utf-8"))
        count = verify_snapshot(snapshot, args.cache)
    except (OSError, ValueError, KeyError, TypeError) as error:
        parser.exit(1, f"{error}\n")
    print(f"Verified the index, manifest and {count} TIPO specification checksums")


if __name__ == "__main__":
    main()

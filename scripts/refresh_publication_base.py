"""Refresh a publication manifest's base hashes at authoring time.

Run this only after reviewing a manifest locally and before committing it. Never run
it in the publication workflow: rebasing there would defeat stale-data protection.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import sys

import apply_publication

ROOT = Path(__file__).resolve().parents[1]


def refresh(root: Path, manifest_path: Path) -> dict[str, str]:
    document = apply_publication.read_json(manifest_path)
    operations = apply_publication.parse_manifest(document)
    if not any(operations[kind]["upsert"] or operations[kind]["remove"] for kind in operations):
        raise apply_publication.PublicationError("manifest has no operations; base refresh skipped")
    document["base"] = apply_publication.manifest_base(root)
    apply_publication.atomic_write(
        manifest_path,
        json.dumps(document, ensure_ascii=False, indent=2) + "\n",
    )
    return document["base"]


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=ROOT)
    parser.add_argument("--manifest", type=Path)
    args = parser.parse_args()
    root = args.root.resolve()
    manifest_path = args.manifest or root / "candidates" / "publish.json"
    try:
        refresh(root, manifest_path)
    except apply_publication.PublicationError as exc:
        print(f"Base refresh rejected: {exc}", file=sys.stderr)
        return 1
    print("Publication base refreshed from the current formal JSON")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

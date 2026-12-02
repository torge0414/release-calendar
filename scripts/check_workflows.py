"""Validate GitHub Actions YAML and repository-specific workflow invariants."""
from __future__ import annotations

import argparse
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parents[1]


def strings(value):
    if isinstance(value, str):
        yield value
    elif isinstance(value, dict):
        for child in value.values():
            yield from strings(child)
    elif isinstance(value, list):
        for child in value:
            yield from strings(child)


def validate_document(path: Path, document: dict) -> list[str]:
    errors = []
    if not isinstance(document, dict):
        return [f"{path.name}: workflow root must be a mapping"]
    triggers = document.get("on", document.get(True))
    if not isinstance(triggers, (dict, str, list)):
        errors.append(f"{path.name}: missing or invalid 'on' triggers")
    jobs = document.get("jobs")
    if not isinstance(jobs, dict) or not jobs:
        errors.append(f"{path.name}: jobs must be a non-empty mapping")
        jobs = {}
    if path.name == "monthly-prep.yml":
        if isinstance(triggers, dict) and "schedule" in triggers:
            errors.append(f"{path.name}: scheduled monthly preparation is not allowed")
        if not isinstance(triggers, dict) or "workflow_dispatch" not in triggers:
            errors.append(f"{path.name}: workflow_dispatch is required")
    if path.name == "daily-scores.yml":
        schedules = triggers.get("schedule") if isinstance(triggers, dict) else None
        if not isinstance(schedules, list) or len(schedules) != 2:
            errors.append(f"{path.name}: expected the existing two daily schedules")
    if path.name == "publish-selection.yml":
        paths = triggers.get("push", {}).get("paths") if isinstance(triggers, dict) else None
        if paths != ["candidates/publish.json"]:
            errors.append(f"{path.name}: push must only listen to candidates/publish.json")
        for text in strings(jobs):
            if "pages/builds" in text and re.search(r"\|\s*\.id\b", text):
                errors.append(f"{path.name}: Pages dedup must use the build URL, not the absent id field")
    for job_name, job in jobs.items():
        steps = job.get("steps") if isinstance(job, dict) else None
        if not isinstance(steps, list):
            errors.append(f"{path.name}:{job_name}: steps must be a list")
            continue
        step_ids = {step.get("id") for step in steps if isinstance(step, dict) and step.get("id")}
        for index, step in enumerate(steps, 1):
            if not isinstance(step, dict):
                errors.append(f"{path.name}:{job_name}: step {index} must be a mapping")
                continue
            condition = step.get("if")
            if isinstance(condition, str) and condition.startswith("!"):
                errors.append(
                    f"{path.name}:{job_name}: step {index} uses invalid YAML ! tag syntax; "
                    "wrap negation as ${{ ! … }}"
                )
            for text in strings(step):
                if text.count("${{") != text.count("}}"):
                    errors.append(f"{path.name}:{job_name}: step {index} has unbalanced expression braces")
                for reference in re.findall(r"steps\.([A-Za-z0-9_-]+)\.outputs", text):
                    if reference not in step_ids:
                        errors.append(f"{path.name}:{job_name}: step {index} references unknown step id {reference}")
    return errors


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=ROOT)
    args = parser.parse_args()
    try:
        import yaml
    except ImportError:
        print("PyYAML is required: python -m pip install -r scripts/requirements-workflows.txt", file=sys.stderr)
        return 2
    errors = []
    paths = sorted((args.root / ".github" / "workflows").glob("*.yml"))
    if not paths:
        errors.append("no workflow files found")
    for path in paths:
        try:
            document = yaml.safe_load(path.read_text(encoding="utf-8"))
        except (UnicodeError, yaml.YAMLError) as exc:
            errors.append(f"{path.name}: YAML parse failed: {exc}")
            continue
        errors.extend(validate_document(path, document))
    for error in errors:
        print(error, file=sys.stderr)
    if errors:
        return 1
    print(f"Workflow YAML and repository rules valid ({len(paths)} files)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

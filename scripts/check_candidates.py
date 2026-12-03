"""Report unusable or degraded monthly candidate snapshots."""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def game_source_errors(snapshot: dict) -> list[str]:
    return [
        error for error in snapshot.get("errors", [])
        if error.startswith(("wikipedia games", "steam upcoming", "gameinformer schedule"))
    ]


def candidate_errors(snapshot: dict, review: dict | None = None) -> list[str]:
    games = snapshot.get("games")
    if not isinstance(games, list):
        return ["candidate games must be a list"]
    source_errors = game_source_errors(snapshot)
    if not games and source_errors:
        if (review and review.get("games")
                and review.get("preparation_run") == snapshot.get("run_id")):
            return []
        return [
            "game candidates are empty after source failures: " + "; ".join(source_errors)
        ]
    return []


def candidate_warnings(snapshot: dict, review: dict | None = None) -> list[str]:
    status = snapshot.get("source_status", {}).get("games", {})
    if status.get("fallback_used") and snapshot.get("games"):
        return [
            "Wikipedia game collection was incomplete; Steam and Game Informer fallbacks brought the candidate "
            f"list to {len(snapshot['games'])} entries. Review the original errors in candidates/latest.json."
        ]
    source_errors = game_source_errors(snapshot)
    if snapshot.get("games") and source_errors:
        return [
            f"Some game sources failed; using {len(snapshot['games'])} candidates "
            f"from the remaining sources: {'; '.join(source_errors)}"
        ]
    if (not snapshot.get("games") and review and review.get("games")
            and review.get("preparation_run") == snapshot.get("run_id")):
        return [
            f"Wikipedia game collection failed; using {len(review['games'])} "
            "manually reviewed changes from candidates/review.json."
        ]
    return []


def review_errors(review: dict) -> list[str]:
    if not isinstance(review, dict) or review.get("version") != 1:
        return ["review version must be integer 1"]
    errors = []
    if not isinstance(review.get("window"), list) or len(review["window"]) != 3:
        errors.append("review window must contain three months")
    for section in ("games", "excluded"):
        items = review.get(section)
        if not isinstance(items, list):
            errors.append(f"review {section} must be a list")
            continue
        for item in items:
            if not isinstance(item, dict) or not isinstance(item.get("title"), str) or not item["title"].strip():
                errors.append(f"review {section} contains an invalid title")
                continue
            if item.get("decision") not in {"add", "update", "exclude", "defer"}:
                errors.append(f"review {item['title']}: invalid decision")
            sources = item.get("sources")
            if not isinstance(sources, list) or any(not isinstance(url, str) or not url.startswith("https://") for url in sources):
                errors.append(f"review {item['title']}: sources must be HTTPS URLs")
            elif item.get("decision") in {"add", "update"} and not sources:
                errors.append(f"review {item['title']}: add/update requires a source")
            if not isinstance(item.get("reason"), str) or not item["reason"].strip():
                errors.append(f"review {item['title']}: reason is required")
    if not isinstance(review.get("movies"), dict) or not review["movies"].get("decision"):
        errors.append("review movies decision is required")
    return errors


def main() -> int:
    path = ROOT / "candidates" / "latest.json"
    snapshot = json.loads(path.read_text(encoding="utf-8"))
    review_path = ROOT / "candidates" / "review.json"
    review = None
    if review_path.exists():
        review = json.loads(review_path.read_text(encoding="utf-8"))
    for warning in candidate_warnings(snapshot, review):
        print("::warning::" + warning)
    errors = candidate_errors(snapshot, review)
    if review is not None:
        errors.extend(review_errors(review))
    for error in errors:
        print("::error::" + error)
    if errors:
        return 1
    print(f"Candidate source health valid: {len(snapshot.get('games', []))} game candidates")
    if review is not None:
        print(f"Manual review audit valid: {len(review.get('games', []))} changes, {len(review.get('excluded', []))} exclusions/deferrals")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

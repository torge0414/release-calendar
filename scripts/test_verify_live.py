"""Tests for live publication verification."""
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import verify_live


class LiveVerificationTests(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory()
        self.root = Path(self.temporary.name)
        self.commit = "a" * 40
        self.document = {"groups": [{"year": 2026, "month": 12}]}
        for name in verify_live.FILES:
            (self.root / name).write_text(json.dumps(self.document), encoding="utf-8")

    def tearDown(self):
        self.temporary.cleanup()

    def test_built_for_commit_skips_errors_and_other_commits(self):
        builds = [
            {"commit": self.commit, "status": "errored"},
            {"commit": "b" * 40, "status": "built"},
            {"commit": self.commit, "status": "built", "id": 123},
        ]
        self.assertEqual(verify_live.built_for_commit(builds, self.commit)["id"], 123)

    def test_built_for_commit_rejects_unbuilt_commit(self):
        self.assertIsNone(verify_live.built_for_commit([{"commit": self.commit, "status": "building"}], self.commit))

    def test_live_json_match(self):
        matched = verify_live.assert_live_matches(self.root, self.commit, lambda url: self.document)
        self.assertEqual(matched, list(verify_live.FILES))

    def test_live_json_mismatch_is_rejected(self):
        with self.assertRaisesRegex(verify_live.LiveVerificationError, "does not match"):
            verify_live.assert_live_matches(self.root, self.commit, lambda url: {"groups": []})

    def test_verify_combines_pages_and_json(self):
        build = {"commit": self.commit, "status": "built", "updated_at": "2026-12-02T00:00:00Z"}
        result = verify_live.verify(self.root, self.commit, 0, 0, lambda url: [build] if "pages/builds" in url else self.document)
        self.assertEqual(result["pages"], "built")
        self.assertEqual(result["matched"], list(verify_live.FILES))

    def test_github_api_uses_read_only_gh_fallback_without_token(self):
        with patch.dict(verify_live.os.environ, {}, clear=True), \
                patch.object(verify_live.shutil, "which", return_value="/usr/bin/gh"), \
                patch.object(verify_live.subprocess, "check_output", return_value="[]") as call:
            result = verify_live.fetch_json("https://api.github.com/repos/example/project/pages/builds?per_page=1")
        self.assertEqual(result, [])
        self.assertEqual(call.call_args.args[0], ["gh", "api", "repos/example/project/pages/builds?per_page=1"])


if __name__ == "__main__":
    unittest.main()

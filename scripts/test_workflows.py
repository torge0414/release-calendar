"""Tests for repository-specific GitHub Actions validation."""
from pathlib import Path
import unittest

import check_workflows


class WorkflowRuleTests(unittest.TestCase):
    def document(self, condition=None, monthly=True):
        step = {"run": "python scripts/monthly_prep.py"}
        if condition is not None:
            step["if"] = condition
        return {
            "on": {"workflow_dispatch": None},
            "jobs": {"prep": {"steps": [step]}},
        }

    def test_manual_monthly_workflow_is_valid(self):
        self.assertEqual(check_workflows.validate_document(Path("monthly-prep.yml"), self.document()), [])

    def test_leading_exclamation_is_explained(self):
        errors = check_workflows.validate_document(Path("monthly-prep.yml"), self.document("!inputs.example"))
        self.assertIn("invalid YAML ! tag syntax", errors[0])

    def test_explicit_negation_expression_is_valid(self):
        document = self.document("${{ ! inputs.example }}")
        self.assertEqual(check_workflows.validate_document(Path("monthly-prep.yml"), document), [])

    def test_monthly_schedule_is_rejected(self):
        document = self.document()
        document["on"]["schedule"] = [{"cron": "0 0 * * *"}]
        self.assertIn("scheduled monthly preparation is not allowed", check_workflows.validate_document(Path("monthly-prep.yml"), document)[0])

    def test_unknown_step_output_is_rejected(self):
        document = self.document()
        document["jobs"]["prep"]["steps"][0]["run"] = 'echo "${{ steps.missing.outputs.value }}"'
        self.assertIn("unknown step id missing", check_workflows.validate_document(Path("monthly-prep.yml"), document)[0])

    def test_daily_schedule_is_preserved(self):
        document = {
            "on": {"schedule": [{"cron": "0 0 * * *"}, {"cron": "0 10 * * *"}]},
            "jobs": {"update": {"steps": [{"run": "python scripts/update_scores.py"}]}},
        }
        self.assertEqual(check_workflows.validate_document(Path("daily-scores.yml"), document), [])

    def publish_document(self, field):
        return {
            "on": {"push": {"paths": ["candidates/publish.json"]}},
            "jobs": {"publish": {"steps": [{"run": f"gh api repos/example/pages/builds | .{field}"}]}},
        }

    def test_pages_dedup_uses_url(self):
        self.assertEqual(check_workflows.validate_document(Path("publish-selection.yml"), self.publish_document("url")), [])

    def test_pages_dedup_rejects_absent_id_field(self):
        errors = check_workflows.validate_document(Path("publish-selection.yml"), self.publish_document("id"))
        self.assertIn("absent id field", errors[0])


if __name__ == "__main__":
    unittest.main()

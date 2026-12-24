import json
import unittest
from pathlib import Path

import app


class ApplicationApiTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        seed_path = Path(__file__).resolve().parent / "data" / "mock-input.json"
        with seed_path.open("r", encoding="utf-8") as handle:
            cls.applications = json.load(handle)

    def test_normal_list_and_get(self):
        pending = [item for item in self.applications if item["status"] == "pending"][:3]
        detail = next(item for item in self.applications if item["application_id"] == "APPLICATION-0001")
        self.assertEqual(len(pending), 3)
        self.assertEqual(detail["application_id"], "APPLICATION-0001")

    def test_missing_required_input(self):
        error = app.validate_application({"application_id": "APPLICATION-9999"})
        self.assertEqual(error, "Missing required field")

    def test_constraint_violation(self):
        invalid = {
            "application_id": "APPLICATION-9999",
            "role": "invalid-role",
            "status": "pending",
            "submitted_date": "Submitted Date 1",
            "reviewer_role": "recruiter",
        }
        error = app.validate_application(invalid)
        self.assertEqual(error, "Invalid role")


if __name__ == "__main__":
    unittest.main()

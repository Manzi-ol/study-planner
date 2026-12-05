import unittest
from datetime import date, timedelta

from app import app
from planner import normalize_topics, plan


class PlannerTests(unittest.TestCase):
    def test_plan_covers_every_day_and_topic(self):
        result = plan(
            [{"name": "Algebra", "weight": 5}, {"name": "Biology", "weight": 3}, "History"],
            3,
            "2026-06-11",
            "2026-06-01",
        )
        self.assertEqual(result["days"], 10)
        self.assertEqual(len(result["schedule"]), 10)
        names = {session["topic"] for day in result["schedule"] for session in day["sessions"]}
        self.assertTrue({"Algebra", "Biology", "History"}.issubset(names))

    def test_daily_hours_match_capacity(self):
        result = plan(["Maths", "Physics"], 2.5, "2026-06-06", "2026-06-01")
        for day in result["schedule"]:
            self.assertAlmostEqual(day["total_hours"], 2.5, places=2)
        self.assertAlmostEqual(result["total_hours"], 12.5, places=2)

    def test_weights_shift_hours(self):
        result = plan(
            [{"name": "Hard", "weight": 5}, {"name": "Easy", "weight": 1}],
            2,
            "2026-06-11",
            "2026-06-01",
        )
        self.assertGreater(result["topic_hours"]["Hard"], result["topic_hours"]["Easy"])

    def test_topic_names_are_deduplicated(self):
        topics = normalize_topics(["Maths", "maths", {"name": "Maths", "weight": 5}])
        self.assertEqual(len(topics), 1)

    def test_review_fills_leftover_time(self):
        result = plan(["Only topic"], 4, "2026-06-04", "2026-06-01")
        topics = {session["topic"] for day in result["schedule"] for session in day["sessions"]}
        self.assertIn("Review and practice", topics)

    def test_rejects_empty_topics(self):
        with self.assertRaises(ValueError):
            plan([], 2, "2026-06-10")

    def test_rejects_past_exam_date(self):
        with self.assertRaises(ValueError):
            plan(["Maths"], 2, "2020-01-01", "2026-01-01")

    def test_rejects_bad_hours(self):
        with self.assertRaises(ValueError):
            plan(["Maths"], 0, "2026-06-10")

    def test_rejects_bad_weight(self):
        with self.assertRaises(ValueError):
            plan([{"name": "Maths", "weight": 9}], 2, "2026-06-10")


class PlannerApiTests(unittest.TestCase):
    def setUp(self):
        self.client = app.test_client()
        self.exam = (date.today() + timedelta(days=5)).isoformat()

    def test_index_loads(self):
        response = self.client.get("/")
        self.assertEqual(response.status_code, 200)
        self.assertIn(b"Study Planner", response.data)

    def test_api_builds_plan_from_string_topics(self):
        response = self.client.post(
            "/api/plan",
            json={"topics": "Maths\nBiology", "hours_per_day": 2, "exam_date": self.exam},
        )
        self.assertEqual(response.status_code, 200)
        data = response.get_json()
        self.assertEqual(data["days"], 5)
        self.assertEqual(len(data["schedule"]), 5)

    def test_api_validates(self):
        response = self.client.post("/api/plan", json={"topics": [], "exam_date": self.exam})
        self.assertEqual(response.status_code, 400)


if __name__ == "__main__":
    unittest.main()
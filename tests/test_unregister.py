import unittest
from unittest.mock import patch

import httpx

from src.app import app


class UnregisterTests(unittest.IsolatedAsyncioTestCase):
    async def asyncSetUp(self):
        self.activities = {
            "Chess Club": {
                "max_participants": 4,
                "participants": ["student+chess@example.com", "other@example.com"],
            }
        }
        self.activities_patch = patch("src.app.activities", self.activities)
        self.activities_patch.start()
        self.addCleanup(self.activities_patch.stop)
        self.client = httpx.AsyncClient(
            transport=httpx.ASGITransport(app=app), base_url="http://test"
        )
        self.addAsyncCleanup(self.client.aclose)

    async def test_unregister_removes_only_selected_student(self):
        response = await self.client.delete(
            "/activities/Chess%20Club/signup",
            params={"email": "student+chess@example.com"},
        )
        self.assertEqual(response.status_code, 200)
        activities = (await self.client.get("/activities")).json()
        self.assertEqual(activities["Chess Club"]["participants"], ["other@example.com"])

    async def test_unregister_missing_activity_or_student(self):
        for path, email in (
            ("/activities/Unknown/signup", "other@example.com"),
            ("/activities/Chess%20Club/signup", "missing@example.com"),
        ):
            with self.subTest(path=path):
                response = await self.client.delete(path, params={"email": email})
                self.assertEqual(response.status_code, 404)
        self.assertEqual(len(self.activities["Chess Club"]["participants"]), 2)

    async def test_unregister_removes_legacy_duplicate_signups(self):
        self.activities["Chess Club"]["participants"].append("other@example.com")
        response = await self.client.delete(
            "/activities/Chess%20Club/signup", params={"email": "other@example.com"}
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            self.activities["Chess Club"]["participants"], ["student+chess@example.com"]
        )


if __name__ == "__main__":
    unittest.main()

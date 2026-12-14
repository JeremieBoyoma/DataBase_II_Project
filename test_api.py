"""Small tests for the FastAPI backend."""

import unittest

from fastapi.testclient import TestClient

from main import app


class ApiTests(unittest.TestCase):
    def setUp(self):
        self.client = TestClient(app)

    def test_health_endpoint(self):
        response = self.client.get("/health")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), {"status": "ok"})

    def test_create_and_delete_festival(self):
        response = self.client.post(
            "/api/festivals",
            json={
                "nom": "API Test Festival",
                "lieu": "Test City",
                "date_debut": "2028-01-10",
                "date_fin": "2028-01-12",
            },
        )
        self.assertEqual(response.status_code, 201)
        festival_id = response.json()["id"]

        try:
            get_response = self.client.get(f"/api/festivals/{festival_id}")
            self.assertEqual(get_response.status_code, 200)
            self.assertEqual(get_response.json()["nom"], "API Test Festival")
        finally:
            delete_response = self.client.delete(f"/api/festivals/{festival_id}")
            self.assertEqual(delete_response.status_code, 200)

    def test_festival_end_date_must_not_be_before_start_date(self):
        response = self.client.post(
            "/api/festivals",
            json={
                "nom": "Invalid Festival",
                "lieu": "Test City",
                "date_debut": "2028-02-10",
                "date_fin": "2028-02-01",
            },
        )
        self.assertEqual(response.status_code, 400)


if __name__ == "__main__":
    unittest.main()

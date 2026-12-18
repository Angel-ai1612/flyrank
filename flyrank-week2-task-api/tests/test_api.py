import unittest

from fastapi.testclient import TestClient
import main


class TaskAPITest(unittest.TestCase):
    def setUp(self):
        self.saved_tasks = [task.copy() for task in main.tasks]
        self.saved_next_id = main.next_id
        self.client = TestClient(main.app)

    def tearDown(self):
        self.client.close()
        main.tasks[:] = self.saved_tasks
        main.next_id = self.saved_next_id

    def test_health_and_crud(self):
        self.assertEqual(self.client.get("/health").json(), {"status": "ok"})
        response = self.client.post("/tasks", json={"title": "  Review PR  "})
        self.assertEqual(response.status_code, 201)
        task = response.json()
        self.assertEqual(task["title"], "Review PR")
        self.assertFalse(task["done"])
        url = f"/tasks/{task['id']}"
        self.assertEqual(self.client.get(url).json(), task)
        self.assertIn(task, self.client.get("/tasks").json())
        updated = self.client.put(url, json={"done": True})
        self.assertEqual(updated.status_code, 200)
        self.assertTrue(updated.json()["done"])
        deleted = self.client.delete(url)
        self.assertEqual(deleted.status_code, 204)
        self.assertEqual(deleted.content, b"")
        self.assertEqual(self.client.get(url).status_code, 404)

    def test_invalid_titles_and_missing_tasks(self):
        self.assertEqual(self.client.post("/tasks", json={"title": "   "}).status_code, 400)
        self.assertEqual(self.client.post("/tasks", json={}).status_code, 422)
        original = main.tasks[0].copy()
        self.assertEqual(self.client.put(f"/tasks/{original['id']}", json={"title": " "}).status_code, 400)
        self.assertEqual(main.tasks[0], original)
        missing = main.next_id + 1000
        self.assertEqual(self.client.put(f"/tasks/{missing}", json={"done": True}).status_code, 404)
        self.assertEqual(self.client.delete(f"/tasks/{missing}").status_code, 404)


if __name__ == "__main__":
    unittest.main()

import os
import tempfile
import unittest

os.environ["DATABASE_PATH"] = os.path.join(tempfile.mkdtemp(), "test.db")
os.environ["REVIEWER_PASSWORD"] = "test-password"

import app as campus
from dsa import HashTable, Queue, Stack, bubble_sort, insertion_sort


class CampusFindTests(unittest.TestCase):
    def setUp(self):
        self.client = campus.app.test_client()
        self.client.get("/")

    def post(self, url, **data):
        with self.client.session_transaction() as s:
            data["token"] = s["token"]
        return self.client.post(url, data=data, follow_redirects=True)

    def login(self):
        self.post("/claims", password="test-password")

    def test_empty_stack_and_queue(self):
        self.assertIsNone(Stack().pop())
        self.assertIsNone(Queue().dequeue())

    def test_missing_key(self):
        self.assertIsNone(HashTable().get("absent"))

    def test_collisions(self):
        table = HashTable(1)
        table.put("a", 1)
        table.put("b", 2)
        self.assertEqual((table.get("a"), table.get("b")), (1, 2))

    def test_sorts_agree(self):
        data = [3, 1, 2, 1]
        for sorter in (bubble_sort, insertion_sort):
            self.assertEqual(sorter(data, lambda x: x)[0], [1, 1, 2, 3])

    def test_failed_search(self):
        self.assertIn(b"No records found", self.client.get("/?q=zzz").data)

    def test_no_match(self):
        self.assertIn(b"No match yet", self.client.get("/?match=60").data)

    def test_delete_needs_login(self):
        self.assertEqual(self.post("/delete/1").status_code, 403)

    def test_undo_is_lifo(self):
        self.login()
        self.post("/delete/3")
        self.post("/delete/4")
        self.post("/undo")
        self.assertIsNotNone(campus.registry.by_id.get(4))
        self.assertIsNone(campus.registry.by_id.get(3))
        self.post("/undo")
        self.assertIsNotNone(campus.registry.by_id.get(3))

    def test_multiple_claims_in_order(self):
        self.login()
        first = campus.claims.peek()
        self.post("/claims", claim=str(first[0]), decision="approve")
        self.assertEqual(campus.registry.by_id.get(first[1]).status, "returned")
        second = campus.claims.peek()
        self.assertGreater(second[0], first[0])
        response = self.post("/claims", claim=str(second[0]), decision="approve")
        self.assertIn(b"Claim rejected", response.data)


if __name__ == "__main__":
    unittest.main()

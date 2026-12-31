import io
import json
import sys
import unittest
from pathlib import Path
from wsgiref.util import setup_testing_defaults


sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "linux"))
from app import application, reset_store


def request(method, path, body=None):
    environ = {}
    setup_testing_defaults(environ)
    encoded_body = b"" if body is None else json.dumps(body).encode("utf-8")
    environ.update(
        {
            "PATH_INFO": path,
            "REQUEST_METHOD": method,
            "CONTENT_LENGTH": str(len(encoded_body)),
            "wsgi.input": io.BytesIO(encoded_body),
        }
    )
    response = {}

    def start_response(status, headers):
        response["status"] = int(status.split(" ", 1)[0])
        response["headers"] = dict(headers)

    payload = b"".join(application(environ, start_response))
    value = json.loads(payload) if payload else None
    return response["status"], value


class FakeRestApiTests(unittest.TestCase):
    def setUp(self):
        reset_store()

    def test_resource_collections_and_models(self):
        expected_fields = {
            "Activities": {"id", "title", "dueDate", "completed"},
            "Authors": {"id", "idBook", "firstName", "lastName"},
            "Books": {"id", "title", "description", "pageCount", "excerpt", "publishDate"},
            "CoverPhotos": {"id", "idBook", "url"},
            "Users": {"id", "userName", "password"},
        }
        for resource, fields in expected_fields.items():
            with self.subTest(resource=resource):
                status, records = request("GET", f"/api/v1/{resource}")
                self.assertEqual(status, 200)
                self.assertTrue(records)
                self.assertTrue(fields.issubset(records[0]))

    def test_author_crud_and_book_filter(self):
        status, authors = request("GET", "/api/v1/Authors")
        self.assertEqual(status, 200)
        self.assertEqual(request("GET", "/api/v1/Authors/1")[0], 200)
        self.assertTrue(request("GET", "/api/v1/Authors/Books/2")[1])

        status, created = request(
            "POST",
            "/api/v1/Authors",
            {"id": 0, "idBook": 2, "firstName": "Regression", "lastName": "Test"},
        )
        self.assertEqual(status, 200)
        self.assertGreater(created["id"], max(author["id"] for author in authors))
        self.assertEqual(request("GET", f"/api/v1/Authors/{created['id']}")[1], created)

        updated = {**created, "lastName": "Updated"}
        self.assertEqual(
            request("PUT", f"/api/v1/Authors/{created['id']}", updated)[1],
            updated,
        )
        self.assertEqual(request("DELETE", f"/api/v1/Authors/{created['id']}")[0], 200)
        self.assertEqual(request("GET", f"/api/v1/Authors/{created['id']}")[0], 404)

    def test_invalid_json_and_unknown_routes_are_reported(self):
        self.assertEqual(request("POST", "/api/v1/Authors", [])[0], 400)
        self.assertEqual(request("GET", "/api/v1/Missing")[0], 404)


if __name__ == "__main__":
    unittest.main()

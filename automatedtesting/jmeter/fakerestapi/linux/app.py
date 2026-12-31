import json
from copy import deepcopy
from datetime import date, timedelta
from http import HTTPStatus
from threading import RLock


def _seed_data():
    return {
        "activities": [
            {
                "id": item_id,
                "title": f"Activity {item_id}",
                "dueDate": (date(2024, 1, 1) + timedelta(days=item_id)).isoformat()
                + "T00:00:00Z",
                "completed": item_id % 2 == 0,
            }
            for item_id in range(1, 11)
        ],
        "authors": [
            {
                "id": item_id,
                "idBook": (item_id % 5) + 1,
                "firstName": f"First{item_id}",
                "lastName": f"Last{item_id}",
            }
            for item_id in range(1, 11)
        ],
        "books": [
            {
                "id": item_id,
                "title": f"Book {item_id}",
                "description": f"Description for book {item_id}",
                "pageCount": 100 + item_id,
                "excerpt": f"Excerpt for book {item_id}",
                "publishDate": (date(2020, 1, 1) + timedelta(days=item_id)).isoformat()
                + "T00:00:00Z",
            }
            for item_id in range(1, 11)
        ],
        "coverphotos": [
            {
                "id": item_id,
                "idBook": (item_id % 5) + 1,
                "url": f"https://example.org/covers/{item_id}.jpg",
            }
            for item_id in range(1, 11)
        ],
        "users": [
            {
                "id": item_id,
                "userName": f"user{item_id}",
                "password": f"password{item_id}",
            }
            for item_id in range(1, 11)
        ],
    }


_data = _seed_data()
_lock = RLock()
_resources = {"activities", "authors", "books", "coverphotos", "users"}


def reset_store():
    global _data
    with _lock:
        _data = _seed_data()


def _respond(start_response, status, value=None):
    body = b"" if value is None else json.dumps(value).encode("utf-8")
    headers = [("Content-Length", str(len(body)))]
    if value is not None:
        headers.append(("Content-Type", "application/json; charset=utf-8"))
    start_response(f"{status.value} {status.phrase}", headers)
    return [body]


def _read_json(environ):
    try:
        length = int(environ.get("CONTENT_LENGTH") or 0)
        value = json.loads(environ["wsgi.input"].read(length).decode("utf-8"))
    except (KeyError, UnicodeDecodeError, json.JSONDecodeError, ValueError):
        return None
    return value if isinstance(value, dict) else None


def _matching_records(resource, book_id):
    if resource == "authors":
        return [record for record in _data[resource] if record["idBook"] == book_id]
    if resource == "coverphotos":
        return [record for record in _data[resource] if record["idBook"] == book_id]
    return None


def application(environ, start_response):
    path = [part for part in environ.get("PATH_INFO", "").split("/") if part]
    method = environ.get("REQUEST_METHOD", "GET").upper()

    if path == [] and method == "GET":
        return _respond(
            start_response,
            HTTPStatus.OK,
            {"name": "FakeRestAPI", "version": "1.0", "runtime": "Python"},
        )

    if len(path) < 3 or path[0].lower() != "api" or path[1].lower() != "v1":
        return _respond(start_response, HTTPStatus.NOT_FOUND, {"message": "Not found"})

    resource = path[2].lower()
    if resource not in _resources:
        return _respond(start_response, HTTPStatus.NOT_FOUND, {"message": "Not found"})

    with _lock:
        if len(path) == 3:
            if method == "GET":
                return _respond(start_response, HTTPStatus.OK, deepcopy(_data[resource]))
            if method == "POST":
                record = _read_json(environ)
                if record is None:
                    return _respond(
                        start_response,
                        HTTPStatus.BAD_REQUEST,
                        {"message": "A JSON object is required"},
                    )
                record_id = record.get("id")
                existing_ids = {item["id"] for item in _data[resource]}
                if not isinstance(record_id, int) or record_id <= 0 or record_id in existing_ids:
                    record_id = max(existing_ids, default=0) + 1
                record["id"] = record_id
                _data[resource].append(record)
                return _respond(start_response, HTTPStatus.OK, record)
            return _respond(start_response, HTTPStatus.METHOD_NOT_ALLOWED)

        if len(path) == 5 and path[3].lower() in {"books", "bookid"}:
            if method != "GET" or resource not in {"authors", "coverphotos"}:
                return _respond(start_response, HTTPStatus.METHOD_NOT_ALLOWED)
            try:
                book_id = int(path[4])
            except ValueError:
                return _respond(start_response, HTTPStatus.BAD_REQUEST, {"message": "Invalid id"})
            return _respond(
                start_response,
                HTTPStatus.OK,
                _matching_records(resource, book_id),
            )

        if len(path) != 4:
            return _respond(start_response, HTTPStatus.NOT_FOUND, {"message": "Not found"})
        try:
            record_id = int(path[3])
        except ValueError:
            return _respond(start_response, HTTPStatus.BAD_REQUEST, {"message": "Invalid id"})

        records = _data[resource]
        record_index = next(
            (index for index, item in enumerate(records) if item["id"] == record_id),
            None,
        )
        if method == "GET":
            if record_index is None:
                return _respond(start_response, HTTPStatus.NOT_FOUND, {"message": "Not found"})
            return _respond(start_response, HTTPStatus.OK, deepcopy(records[record_index]))
        if method == "PUT":
            record = _read_json(environ)
            if record is None:
                return _respond(
                    start_response,
                    HTTPStatus.BAD_REQUEST,
                    {"message": "A JSON object is required"},
                )
            record["id"] = record_id
            if record_index is None:
                records.append(record)
            else:
                records[record_index] = record
            return _respond(start_response, HTTPStatus.OK, record)
        if method == "DELETE":
            if record_index is None:
                return _respond(start_response, HTTPStatus.NOT_FOUND, {"message": "Not found"})
            records.pop(record_index)
            return _respond(start_response, HTTPStatus.OK)
        return _respond(start_response, HTTPStatus.METHOD_NOT_ALLOWED)

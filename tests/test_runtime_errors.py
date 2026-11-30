from __future__ import annotations

import unittest
from uuid import UUID

from fastapi import FastAPI, Request
from fastapi.testclient import TestClient

from app.main import app
from app.runtime_errors import RuntimeErrorMiddleware


class RuntimeErrorTests(unittest.TestCase):
    def test_responses_have_server_generated_request_ids(self) -> None:
        client = TestClient(app)

        with self.assertNoLogs("app.runtime_errors", level="ERROR"):
            success = client.get(
                "/api/health",
                headers={"X-Request-ID": "client-controlled"},
            )
            missing = client.get("/api/runtime-errors/missing")

        self.assertEqual(success.status_code, 200)
        self.assertEqual(missing.status_code, 404)
        self.assertEqual(missing.json(), {"detail": "Not Found"})
        self.assertNotEqual(
            success.headers["x-request-id"],
            "client-controlled",
        )
        self.assertEqual(
            UUID(success.headers["x-request-id"]).version,
            4,
        )
        self.assertNotEqual(
            success.headers["x-request-id"],
            missing.headers["x-request-id"],
        )

    def test_unexpected_failure_is_correlated_and_response_safe(self) -> None:
        fault_app = FastAPI()
        fault_app.add_middleware(RuntimeErrorMiddleware)

        @fault_app.get("/fault/{secret}")
        async def fault(request: Request, secret: str) -> None:
            raise RuntimeError(f"token={secret}, traceback=secret-stack")

        client = TestClient(fault_app)
        with self.assertLogs("app.runtime_errors", level="ERROR") as logs:
            response = client.get(
                "/fault/top-secret",
                headers={"Authorization": "Bearer top-secret"},
            )

        self.assertEqual(response.status_code, 500)
        self.assertEqual(response.text, "Internal Server Error")
        self.assertNotIn("top-secret", response.text)
        self.assertNotIn("traceback", response.text.lower())
        self.assertEqual(len(logs.records), 1)

        record = logs.records[0]
        self.assertEqual(record.getMessage(), "Unhandled request failure")
        self.assertEqual(record.event, "unhandled_request_failure")
        self.assertEqual(record.exception_type, "RuntimeError")
        self.assertEqual(record.request_status, 500)
        self.assertEqual(record.request_method, "GET")
        self.assertEqual(record.request_route, "/fault/{secret}")
        self.assertEqual(record.request_id, response.headers["x-request-id"])
        self.assertNotIn("top-secret", logs.output[0])
        self.assertNotIn("traceback", logs.output[0].lower())
        self.assertIsNone(record.exc_info)


if __name__ == "__main__":
    unittest.main()

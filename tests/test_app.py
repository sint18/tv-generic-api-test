from __future__ import annotations
import shutil
import unittest

from fastapi import HTTPException

from app.logging_utils import LOGS_DIR
from app.main import handle_discover_operations, handle_run_operation


class VapiOperationsAppTests(unittest.TestCase):
    def setUp(self) -> None:
        if LOGS_DIR.exists():
            shutil.rmtree(LOGS_DIR)

    def tearDown(self) -> None:
        if LOGS_DIR.exists():
            shutil.rmtree(LOGS_DIR)

    def test_discover_operations_returns_hardcoded_operations_and_logs_payload(self) -> None:
        payload = {"assistantId": "agent-a", "teamId": "team-a", "message": {"type": "tool-calls"}}

        response = handle_discover_operations(payload)

        self.assertEqual(len(response.operations), 2)
        self.assertEqual(response.operations[0].key, "orders.list")
        self.assertEqual(response.operations[1].key, "orders.get")
        self.assert_log_written("discover-operations")

    def test_discover_operations_returns_vapi_results_shape_for_tool_call_payload(self) -> None:
        payload = {
            "assistantId": "agent-a",
            "teamId": "team-a",
            "message": {
                "toolCallList": [
                    {
                        "id": "discover-call-1",
                        "type": "function",
                        "function": {
                            "name": "discover-operations",
                            "arguments": {},
                        },
                    }
                ]
            },
        }

        response = handle_discover_operations(payload)

        self.assertEqual(response.results[0].toolCallId, "discover-call-1")
        self.assertEqual(response.results[0].result["operations"][0]["key"], "orders.list")
        self.assertEqual(response.results[0].result["operations"][1]["key"], "orders.get")

    def test_run_operation_list_supports_flattened_payload(self) -> None:
        payload = {
            "assistantId": "agent-a",
            "teamId": "team-a",
            "operationKey": "orders.list",
            "input": {"email": "john@example.com"},
        }

        response = handle_run_operation(payload)

        self.assertTrue(response.success)
        self.assertEqual(response.operationKey, "orders.list")
        self.assertEqual(response.result["count"], 1)
        self.assertEqual(response.result["items"][0]["orderId"], "ORD-1001")
        self.assert_log_written("run-operation")

    def test_run_operation_get_supports_flattened_payload(self) -> None:
        payload = {
            "assistantId": "agent-a",
            "teamId": "team-a",
            "operationKey": "orders.get",
            "input": {"orderId": "ORD-1001"},
        }

        response = handle_run_operation(payload)

        self.assertTrue(response.success)
        self.assertEqual(response.operationKey, "orders.get")
        self.assertEqual(response.result["orderId"], "ORD-1001")
        self.assertEqual(response.result["total"], 79.99)

    def test_run_operation_extracts_nested_vapi_arguments(self) -> None:
        payload = {
            "assistantId": "agent-a",
            "teamId": "team-a",
            "message": {
                "toolCallList": [
                    {
                        "id": "test-dev-call-1",
                        "type": "function",
                        "function": {
                            "name": "orders-tool",
                            "arguments": {
                                "operationKey": "orders.list",
                                "input": {"email": "john@example.com"},
                            },
                        },
                    }
                ]
            },
        }

        response = handle_run_operation(payload)

        self.assertTrue(response.results[0].result["success"])
        self.assertEqual(response.results[0].result["result"]["count"], 1)
        self.assertEqual(response.results[0].result["result"]["items"][0]["email"], "john@example.com")

    def test_run_operation_returns_vapi_results_shape_for_tool_call_payload(self) -> None:
        payload = {
            "assistantId": "agent-a",
            "teamId": "team-a",
            "message": {
                "toolCallList": [
                    {
                        "id": "run-call-1",
                        "type": "function",
                        "function": {
                            "name": "orders-tool",
                            "arguments": {
                                "operationKey": "orders.list",
                                "input": {"email": "john@example.com"},
                            },
                        },
                    }
                ]
            },
        }

        response = handle_run_operation(payload)

        self.assertEqual(response.results[0].toolCallId, "run-call-1")
        self.assertIsInstance(response.results[0].result, dict)
        self.assertTrue(response.results[0].result["success"])
        self.assertEqual(response.results[0].result["operationKey"], "orders.list")
        self.assertEqual(response.results[0].result["result"]["count"], 1)

    def test_run_operation_rejects_unknown_operation_key(self) -> None:
        payload = {"operationKey": "orders.delete", "input": {}}

        with self.assertRaises(HTTPException) as context:
            handle_run_operation(payload)

        self.assertEqual(context.exception.status_code, 400)
        self.assertIn("Unsupported operationKey", context.exception.detail)

    def test_run_operation_rejects_missing_order_id(self) -> None:
        payload = {"operationKey": "orders.get", "input": {}}

        with self.assertRaises(HTTPException) as context:
            handle_run_operation(payload)

        self.assertEqual(context.exception.status_code, 422)

    def test_run_operation_rejects_unextractable_vapi_payload(self) -> None:
        payload = {
            "assistantId": "agent-a",
            "teamId": "team-a",
            "message": {"toolCallList": [{"function": {"name": "orders-tool", "arguments": {}}}]},
        }

        response = handle_run_operation(payload)

        self.assertEqual(response.results[0].toolCallId, "unknown-tool-call-id")
        self.assertEqual(response.results[0].error["message"], "Missing tool call ID in Vapi payload.")

    def test_run_operation_returns_vapi_error_with_http_200_style_payload(self) -> None:
        payload = {
            "assistantId": "agent-a",
            "teamId": "team-a",
            "message": {
                "toolCallList": [
                    {
                        "id": "run-call-2",
                        "type": "function",
                        "function": {
                            "name": "orders-tool",
                            "arguments": {
                                "operationKey": "orders.get",
                                "input": {},
                            },
                        },
                    }
                ]
            },
        }

        response = handle_run_operation(payload)

        self.assertEqual(response.results[0].toolCallId, "run-call-2")
        self.assertIsNone(response.results[0].result)
        self.assertIsInstance(response.results[0].error, dict)
        self.assertNotIn("\n", response.results[0].error["message"])

    def assert_log_written(self, endpoint_name: str) -> None:
        endpoint_dir = LOGS_DIR / endpoint_name
        self.assertTrue(endpoint_dir.exists())
        self.assertEqual(len(list(endpoint_dir.glob("*.json"))), 1)


if __name__ == "__main__":
    unittest.main()

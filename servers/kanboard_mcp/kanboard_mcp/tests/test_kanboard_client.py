"""Unit tests for kanboard_mcp.client using a local mock HTTP transport."""

import base64
import unittest

from kanboard_mcp.client import KanboardClient, dispatch_kanboard_tool


class TestKanboardClient(unittest.TestCase):
    def test_basic_auth_headers(self):
        client = KanboardClient(
            url="https://kb.example.com/jsonrpc.php",
            username="jsonrpc",
            token="secret-token",
        )
        headers = client.build_headers()
        expected = base64.b64encode(b"jsonrpc:secret-token").decode("ascii")
        self.assertEqual(headers["Authorization"], f"Basic {expected}")
        self.assertEqual(headers["Content-Type"], "application/json")

    def test_custom_auth_header(self):
        client = KanboardClient(
            url="https://kb.example.com/jsonrpc.php",
            username="alice",
            token="pat-123",
            auth_header="X-API-Auth",
        )
        headers = client.build_headers()
        expected = base64.b64encode(b"alice:pat-123").decode("ascii")
        self.assertEqual(headers["X-API-Auth"], expected)
        self.assertNotIn("Authorization", headers)

    def test_single_rpc_call_and_error(self):
        captured = {}

        def mock_transport(url, headers, payload):
            captured["url"] = url
            captured["payload"] = payload
            if payload["method"] == "failMe":
                return {"jsonrpc": "2.0", "id": payload["id"], "error": {"code": -32601, "message": "Method not found"}}
            return {"jsonrpc": "2.0", "id": payload["id"], "result": [{"id": 1, "name": "Demo"}]}

        client = KanboardClient(
            url="http://localhost/jsonrpc.php",
            username="jsonrpc",
            token="tok",
            transport=mock_transport,
        )
        res = client.call("getAllProjects")
        self.assertEqual(res[0]["name"], "Demo")
        self.assertEqual(captured["payload"]["jsonrpc"], "2.0")

        with self.assertRaises(RuntimeError):
            client.call("failMe")

    def test_batch_rpc_call(self):
        def mock_transport(url, headers, payload):
            return [
                {"jsonrpc": "2.0", "id": item["id"], "result": f"ok:{item['method']}"}
                for item in payload
            ]

        client = KanboardClient(
            url="http://localhost/jsonrpc.php",
            username="jsonrpc",
            token="tok",
            transport=mock_transport,
        )
        res = client.call_batch([
            {"method": "getAllProjects"},
            {"method": "getBoard", "params": [1]},
        ])
        self.assertEqual(res, ["ok:getAllProjects", "ok:getBoard"])

    def test_dispatch_all_15_tools(self):
        seen = []

        def mock_transport(url, headers, payload):
            if isinstance(payload, list):
                seen.append(("BATCH", [p["method"] for p in payload]))
                return [{"jsonrpc": "2.0", "id": p["id"], "result": p["method"]} for p in payload]
            seen.append((payload["method"], payload.get("params")))
            return {"jsonrpc": "2.0", "id": payload["id"], "result": {"ok": payload["method"]}}

        client = KanboardClient(url="http://localhost/jsonrpc.php", username="jsonrpc", token="tok", transport=mock_transport)

        dispatch_kanboard_tool("kanboard_projects", {}, client)
        dispatch_kanboard_tool("kanboard_create_project", {"name": "Workshop", "identifier": "WS"}, client)
        dispatch_kanboard_tool("kanboard_board", {"project_id": 2, "view": "swimlanes"}, client)
        dispatch_kanboard_tool("kanboard_manage_board", {"action": "add_column", "project_id": 2, "title": "QA", "task_limit": 5}, client)
        dispatch_kanboard_tool("kanboard_tasks", {"mode": "search", "project_id": 2, "query": "status:open"}, client)
        dispatch_kanboard_tool("kanboard_create_task", {"project_id": 2, "title": "Ship it", "priority": 3, "tags": ["release"]}, client)
        dispatch_kanboard_tool("kanboard_update_task", {"action": "close", "task_id": 10}, client)
        dispatch_kanboard_tool("kanboard_move_task", {"project_id": 2, "task_id": 10, "column_id": 3, "position": 1, "swimlane_id": 1}, client)
        dispatch_kanboard_tool("kanboard_comments", {"action": "create", "task_id": 10, "user_id": 1, "content": "LGTM"}, client)
        dispatch_kanboard_tool("kanboard_subtasks", {"action": "update", "task_id": 10, "subtask_id": 4, "status": 2, "time_spent": 1.5}, client)
        dispatch_kanboard_tool("kanboard_links", {"action": "create_internal", "task_id": 10, "opposite_task_id": 11, "link_id": 2}, client)
        dispatch_kanboard_tool("kanboard_tags_metadata", {"action": "save_task_metadata", "task_id": 10, "values": {"env": "prod"}}, client)
        dispatch_kanboard_tool("kanboard_actions", {"action": "available_actions"}, client)
        dispatch_kanboard_tool("kanboard_users", {"action": "add_project_user", "project_id": 2, "user_id": 3, "role": "project-manager"}, client)
        dispatch_kanboard_tool("kanboard_rpc", {"calls": [{"method": "getVersion"}, {"method": "getTimezone"}]}, client)

        methods = [m for m, _ in seen]
        self.assertEqual(methods, [
            "getAllProjects",
            "createProject",
            "getAllSwimlanes",
            "addColumn",
            "searchTasks",
            "createTask",
            "closeTask",
            "moveTaskPosition",
            "createComment",
            "updateSubtask",
            "createTaskLink",
            "saveTaskMetadata",
            "getAvailableActions",
            "addProjectUser",
            "BATCH",
        ])


if __name__ == "__main__":
    unittest.main()

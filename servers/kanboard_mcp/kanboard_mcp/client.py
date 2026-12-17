"""
HTTP JSON-RPC 2.0 client for Kanboard's /jsonrpc.php endpoint.
Reference: https://docs.kanboard.org/v1/api/
"""

import base64
from dataclasses import dataclass, field
import itertools
import json
import os
from typing import Any, Dict, List, Optional
import urllib.request


@dataclass
class KanboardClient:
    """HTTP JSON-RPC 2.0 client supporting single and batch Kanboard API calls."""

    url: str
    username: str
    token: str
    auth_header: Optional[str] = None
    timeout: float = 15.0
    transport: Optional[Any] = None
    _id_counter: itertools.count = field(default_factory=lambda: itertools.count(1), repr=False)

    def build_headers(self) -> Dict[str, str]:
        """Build HTTP Basic or custom API_AUTHENTICATION_HEADER headers."""
        headers = {"Content-Type": "application/json"}
        raw = f"{self.username}:{self.token}".encode("utf-8")
        encoded = base64.b64encode(raw).decode("ascii")
        if self.auth_header:
            headers[self.auth_header] = encoded
        else:
            headers["Authorization"] = f"Basic {encoded}"
        return headers

    def _post_json(self, payload: Any) -> Any:
        if self.transport is not None:
            return self.transport(self.url, self.build_headers(), payload)

        try:
            import httpx

            with httpx.Client(timeout=self.timeout) as client:
                resp = client.post(self.url, headers=self.build_headers(), json=payload)
                resp.raise_for_status()
                return resp.json()
        except ImportError:
            req = urllib.request.Request(
                self.url,
                data=json.dumps(payload).encode("utf-8"),
                headers=self.build_headers(),
                method="POST",
            )
            with urllib.request.urlopen(req, timeout=self.timeout) as resp:
                return json.loads(resp.read().decode("utf-8"))

    def call(self, method: str, params: Any = None) -> Any:
        """Execute a single JSON-RPC 2.0 procedure call against Kanboard."""
        payload: Dict[str, Any] = {
            "jsonrpc": "2.0",
            "method": method,
            "id": next(self._id_counter),
        }
        if params is not None:
            payload["params"] = params

        data = self._post_json(payload)
        if "error" in data and data["error"] is not None:
            raise RuntimeError(f"Kanboard RPC error: {data['error']}")
        return data.get("result")

    def call_batch(self, calls: List[Dict[str, Any]]) -> List[Any]:
        """Execute a JSON-RPC 2.0 batch request ([{'method': ..., 'params': ...}, ...])."""
        batch_payload = []
        for item in calls:
            entry: Dict[str, Any] = {
                "jsonrpc": "2.0",
                "method": item["method"],
                "id": next(self._id_counter),
            }
            if item.get("params") is not None:
                entry["params"] = item["params"]
            batch_payload.append(entry)

        responses = self._post_json(batch_payload)
        results: List[Any] = []
        for resp in responses:
            if "error" in resp and resp["error"] is not None:
                raise RuntimeError(f"Kanboard batch RPC error: {resp['error']}")
            results.append(resp.get("result"))
        return results


def get_kanboard_client() -> KanboardClient:
    """Create a KanboardClient from environment variables."""
    url = os.getenv("KANBOARD_URL", "http://localhost/kanboard/jsonrpc.php")
    username = os.getenv("KANBOARD_USER", "jsonrpc")
    token = os.getenv("KANBOARD_TOKEN", "")
    auth_header = os.getenv("KANBOARD_AUTH_HEADER") or None
    if not token:
        raise ValueError("KANBOARD_TOKEN environment variable is required")
    return KanboardClient(url=url, username=username, token=token, auth_header=auth_header)


def _strip_none(d: Dict[str, Any]) -> Dict[str, Any]:
    return {k: v for k, v in d.items() if v is not None and v != ""}


def dispatch_kanboard_tool(tool_name: str, args: Dict[str, Any], client: Optional[KanboardClient] = None) -> Any:
    """Unified dispatcher for all Kanboard v1 JSON-RPC 2.0 MCP tools."""
    kb = client or get_kanboard_client()

    if tool_name == "kanboard_projects":
        pid = args.get("project_id")
        name = args.get("name")
        if pid is not None:
            return kb.call("getProjectById", {"project_id": int(pid)})
        if name:
            return kb.call("getProjectByName", {"name": str(name)})
        return kb.call("getAllProjects")

    if tool_name == "kanboard_create_project":
        params = _strip_none({
            "name": args.get("name"),
            "description": args.get("description") or None,
            "owner_id": int(args["owner_id"]) if args.get("owner_id") is not None else None,
            "identifier": args.get("identifier") or None,
        })
        return kb.call("createProject", params)

    if tool_name == "kanboard_board":
        pid = int(args.get("project_id", 1))
        view = str(args.get("view") or "board").lower()
        view_map = {
            "board": ("getBoard", [pid]),
            "columns": ("getColumns", [pid]),
            "swimlanes": ("getAllSwimlanes", [pid]),
            "categories": ("getAllCategories", [pid]),
            "tags": ("getTagsByProject", [pid]),
            "activity": ("getProjectActivity", {"project_id": pid}),
            "files": ("getAllProjectFiles", [pid]),
        }
        method, params = view_map.get(view, ("getBoard", [pid]))
        return kb.call(method, params)

    if tool_name == "kanboard_manage_board":
        action = str(args.get("action") or "add_column").lower()
        pid = int(args.get("project_id", 1))
        if action == "add_column":
            return kb.call("addColumn", {
                "project_id": pid,
                "title": str(args.get("title") or "New Column"),
                "task_limit": int(args.get("task_limit") or 0),
                "description": str(args.get("description") or ""),
            })
        if action == "add_swimlane":
            return kb.call("addSwimlane", {
                "project_id": pid,
                "name": str(args.get("title") or "New Swimlane"),
                "description": str(args.get("description") or ""),
            })
        if action == "create_category":
            return kb.call("createCategory", {
                "project_id": pid,
                "name": str(args.get("title") or "General"),
            })
        raise ValueError(f"Unknown kanboard_manage_board action: {action}")

    if tool_name == "kanboard_tasks":
        mode = str(args.get("mode") or "list").lower()
        if mode == "get":
            return kb.call("getTask", {"task_id": int(args["task_id"])})
        if mode == "search":
            return kb.call("searchTasks", {"project_id": int(args.get("project_id", 1)), "query": str(args.get("query") or "")})
        if mode == "overdue":
            if args.get("project_id") is not None:
                return kb.call("getOverdueTasksByProject", {"project_id": int(args["project_id"])})
            return kb.call("getOverdueTasks")
        if mode == "files":
            return kb.call("getAllTaskFiles", [int(args["task_id"])])
        return kb.call("getAllTasks", {
            "project_id": int(args.get("project_id", 1)),
            "status_id": int(args.get("status_id", 1)),
        })

    if tool_name == "kanboard_create_task":
        params: Dict[str, Any] = {
            "project_id": int(args.get("project_id", 1)),
            "title": str(args.get("title") or "New Task"),
        }
        for key in ("description", "color_id", "date_due", "date_started", "reference"):
            if args.get(key):
                params[key] = str(args[key])
        for key in ("column_id", "swimlane_id", "category_id", "owner_id", "priority", "score"):
            if args.get(key) is not None:
                params[key] = int(args[key])
        if isinstance(args.get("tags"), list) and args["tags"]:
            params["tags"] = [str(t) for t in args["tags"]]
        return kb.call("createTask", params)

    if tool_name == "kanboard_update_task":
        action = str(args.get("action") or "update").lower()
        tid = int(args["task_id"])
        if action == "open":
            return kb.call("openTask", {"task_id": tid})
        if action == "close":
            return kb.call("closeTask", {"task_id": tid})
        if action == "remove":
            return kb.call("removeTask", {"task_id": tid})
        if action == "duplicate":
            params = _strip_none({
                "task_id": tid,
                "project_id": int(args.get("project_id", 1)),
                "swimlane_id": int(args["swimlane_id"]) if args.get("swimlane_id") is not None else None,
                "column_id": int(args["column_id"]) if args.get("column_id") is not None else None,
                "category_id": int(args["category_id"]) if args.get("category_id") is not None else None,
                "owner_id": int(args["owner_id"]) if args.get("owner_id") is not None else None,
            })
            return kb.call("duplicateTaskToProject", params)
        params = {"id": tid}
        for key in ("title", "description", "color_id", "date_due"):
            if args.get(key) is not None and args.get(key) != "":
                params[key] = str(args[key])
        for key in ("owner_id", "category_id", "priority", "score"):
            if args.get(key) is not None:
                params[key] = int(args[key])
        if isinstance(args.get("tags"), list):
            params["tags"] = [str(t) for t in args["tags"]]
        return kb.call("updateTask", params)

    if tool_name == "kanboard_move_task":
        return kb.call("moveTaskPosition", {
            "project_id": int(args.get("project_id", 1)),
            "task_id": int(args["task_id"]),
            "column_id": int(args["column_id"]),
            "position": int(args.get("position", 1)),
            "swimlane_id": int(args.get("swimlane_id", 1)),
        })

    if tool_name == "kanboard_comments":
        action = str(args.get("action") or "list").lower()
        tid = int(args["task_id"])
        if action == "create":
            return kb.call("createComment", {
                "task_id": tid,
                "user_id": int(args.get("user_id", 1)),
                "content": str(args.get("content") or ""),
            })
        return kb.call("getAllComments", {"task_id": tid})

    if tool_name == "kanboard_subtasks":
        action = str(args.get("action") or "list").lower()
        tid = int(args["task_id"])
        if action == "create":
            params: Dict[str, Any] = {"task_id": tid, "title": str(args.get("title") or "Subtask")}
            if args.get("user_id") is not None:
                params["user_id"] = int(args["user_id"])
            if args.get("time_estimated") is not None:
                params["time_estimated"] = float(args["time_estimated"])
            return kb.call("createSubtask", params)
        if action == "update":
            params = {"id": int(args["subtask_id"]), "task_id": tid}
            if args.get("title"):
                params["title"] = str(args["title"])
            if args.get("status") is not None:
                params["status"] = int(args["status"])
            if args.get("user_id") is not None:
                params["user_id"] = int(args["user_id"])
            if args.get("time_spent") is not None:
                params["time_spent"] = float(args["time_spent"])
            if args.get("time_estimated") is not None:
                params["time_estimated"] = float(args["time_estimated"])
            return kb.call("updateSubtask", params)
        if action == "remove":
            return kb.call("removeSubtask", {"subtask_id": int(args["subtask_id"])})
        return kb.call("getAllSubtasks", {"task_id": tid})

    if tool_name == "kanboard_links":
        action = str(args.get("action") or "list_internal").lower()
        if action == "link_types":
            return kb.call("getAllLinks")
        tid = int(args["task_id"])
        if action == "list_internal":
            return kb.call("getAllTaskLinks", {"task_id": tid})
        if action == "list_external":
            return kb.call("getAllExternalTaskLinks", {"task_id": tid})
        if action == "create_internal":
            return kb.call("createTaskLink", {
                "task_id": tid,
                "opposite_task_id": int(args["opposite_task_id"]),
                "link_id": int(args.get("link_id", 1)),
            })
        if action == "create_external":
            return kb.call("createExternalTaskLink", {
                "task_id": tid,
                "url": str(args["url"]),
                "dependency": str(args.get("dependency") or "related"),
                "type": str(args.get("link_type") or "weblink"),
                "title": str(args.get("title") or ""),
            })
        raise ValueError(f"Unknown kanboard_links action: {action}")

    if tool_name == "kanboard_tags_metadata":
        action = str(args.get("action") or "get_task_metadata").lower()
        if action == "set_task_tags":
            return kb.call("setTaskTags", [int(args["project_id"]), int(args["task_id"]), list(args.get("tags") or [])])
        if action == "get_task_tags":
            return kb.call("getTaskTags", [int(args["task_id"])])
        if action == "get_task_metadata":
            return kb.call("getTaskMetadata", [int(args["task_id"])])
        if action == "save_task_metadata":
            return kb.call("saveTaskMetadata", [int(args["task_id"]), dict(args.get("values") or {})])
        if action == "get_project_metadata":
            return kb.call("getProjectMetadata", [int(args["project_id"])])
        if action == "save_project_metadata":
            return kb.call("saveProjectMetadata", [int(args["project_id"]), dict(args.get("values") or {})])
        raise ValueError(f"Unknown kanboard_tags_metadata action: {action}")

    if tool_name == "kanboard_actions":
        action = str(args.get("action") or "list").lower()
        if action == "available_actions":
            return kb.call("getAvailableActions")
        if action == "available_events":
            return kb.call("getAvailableEvents")
        if action == "create":
            return kb.call("createAction", {
                "project_id": int(args["project_id"]),
                "event_name": str(args["event_name"]),
                "action_name": str(args["action_name"]),
                "params": dict(args.get("params") or {}),
            })
        if action == "remove":
            return kb.call("removeAction", {"action_id": int(args["action_id"])})
        return kb.call("getActions", {"project_id": int(args.get("project_id", 1))})

    if tool_name == "kanboard_users":
        action = str(args.get("action") or "list_users").lower()
        if action == "me":
            return kb.call("getMe")
        if action == "my_projects":
            return kb.call("getMyProjects")
        if action == "my_activity":
            return kb.call("getMyActivityStream")
        if action == "project_users":
            return kb.call("getProjectUsers", [int(args["project_id"])])
        if action == "add_project_user":
            return kb.call("addProjectUser", [
                int(args["project_id"]),
                int(args["user_id"]),
                str(args.get("role") or "project-member"),
            ])
        return kb.call("getAllUsers")

    if tool_name == "kanboard_rpc":
        if args.get("calls") is not None:
            return kb.call_batch(list(args["calls"]))
        method = str(args.get("method") or "")
        if not method:
            raise ValueError("Provide either 'method' (single RPC) or 'calls' (batch RPC array).")
        return kb.call(method, args.get("params"))

    raise ValueError(f"Unknown Kanboard tool: {tool_name}")

"""
Kanboard MCP Server (FastMCP) — JSON-RPC 2.0 client for Kanboard v1 API.

Reference: https://docs.kanboard.org/v1/api/
"""

import json
from typing import Any, Dict, List, Optional

from mcp.server.fastmcp import Context, FastMCP

from kanboard_mcp.client import KanboardClient, get_kanboard_client


def _format_result(result: Any) -> str:
    return json.dumps(result, indent=2)


def _rpc(method: str, params: Any = None) -> str:
    try:
        return _format_result(get_kanboard_client().call(method, params))
    except Exception as exc:
        return f"Error: {exc}"


mcp = FastMCP(
    "KanboardMCP",
    instructions="Manage Kanboard projects, boards, columns, tasks, tags, links, comments, and subtasks via JSON-RPC 2.0.",
)


# --- Projects, Boards, Columns & Swimlanes ---


@mcp.tool()
def kanboard_get_projects(ctx: Context) -> str:
    """List all projects accessible to the configured Kanboard credentials."""
    return _rpc("getAllProjects")


@mcp.tool()
def kanboard_get_project(ctx: Context, project_id: int) -> str:
    """Get project details by project ID."""
    return _rpc("getProjectById", {"project_id": project_id})


@mcp.tool()
def kanboard_create_project(
    ctx: Context,
    name: str,
    description: str = "",
    owner_id: Optional[int] = None,
    identifier: Optional[str] = None,
) -> str:
    """Create a new Kanboard project."""
    params: Dict[str, Any] = {"name": name, "description": description}
    if owner_id is not None:
        params["owner_id"] = owner_id
    if identifier is not None:
        params["identifier"] = identifier
    return _rpc("createProject", params)


@mcp.tool()
def kanboard_get_board(ctx: Context, project_id: int) -> str:
    """Get full board state (swimlanes, columns, and tasks) for a project."""
    return _rpc("getBoard", [project_id])


@mcp.tool()
def kanboard_get_columns(ctx: Context, project_id: int) -> str:
    """List all columns for a project."""
    return _rpc("getColumns", [project_id])


@mcp.tool()
def kanboard_add_column(
    ctx: Context,
    project_id: int,
    title: str,
    task_limit: int = 0,
    description: str = "",
) -> str:
    """Add a new column to a project board."""
    return _rpc(
        "addColumn",
        {"project_id": project_id, "title": title, "task_limit": task_limit, "description": description},
    )


@mcp.tool()
def kanboard_get_swimlanes(ctx: Context, project_id: int) -> str:
    """List all swimlanes for a project."""
    return _rpc("getAllSwimlanes", [project_id])


# --- Tasks ---


@mcp.tool()
def kanboard_get_task(ctx: Context, task_id: int) -> str:
    """Get a single task by ID."""
    return _rpc("getTask", {"task_id": task_id})


@mcp.tool()
def kanboard_get_tasks(ctx: Context, project_id: int, status_id: int = 1) -> str:
    """List tasks for a project (status_id=1 for active/open, 0 for closed)."""
    return _rpc("getAllTasks", {"project_id": project_id, "status_id": status_id})


@mcp.tool()
def kanboard_search_tasks(ctx: Context, project_id: int, query: str) -> str:
    """Search tasks in a project using Kanboard search syntax (e.g. 'assignee:nobody')."""
    return _rpc("searchTasks", {"project_id": project_id, "query": query})


@mcp.tool()
def kanboard_get_overdue_tasks(ctx: Context, project_id: Optional[int] = None) -> str:
    """List overdue tasks globally or for a specific project."""
    if project_id is not None:
        return _rpc("getOverdueTasksByProject", {"project_id": project_id})
    return _rpc("getOverdueTasks")


@mcp.tool()
def kanboard_create_task(
    ctx: Context,
    project_id: int,
    title: str,
    description: str = "",
    column_id: Optional[int] = None,
    owner_id: Optional[int] = None,
    color_id: Optional[str] = None,
    date_due: Optional[str] = None,
    priority: Optional[int] = None,
    tags: Optional[List[str]] = None,
) -> str:
    """Create a task in a Kanboard project. date_due format: 'YYYY-MM-DD HH:MM'."""
    params: Dict[str, Any] = {"project_id": project_id, "title": title, "description": description}
    for key, val in (
        ("column_id", column_id),
        ("owner_id", owner_id),
        ("color_id", color_id),
        ("date_due", date_due),
        ("priority", priority),
        ("tags", tags),
    ):
        if val is not None:
            params[key] = val
    return _rpc("createTask", params)


@mcp.tool()
def kanboard_update_task(
    ctx: Context,
    task_id: int,
    title: Optional[str] = None,
    description: Optional[str] = None,
    color_id: Optional[str] = None,
    owner_id: Optional[int] = None,
    date_due: Optional[str] = None,
    priority: Optional[int] = None,
    tags: Optional[List[str]] = None,
) -> str:
    """Update fields on an existing Kanboard task."""
    params: Dict[str, Any] = {"id": task_id}
    for key, val in (
        ("title", title),
        ("description", description),
        ("color_id", color_id),
        ("owner_id", owner_id),
        ("date_due", date_due),
        ("priority", priority),
        ("tags", tags),
    ):
        if val is not None:
            params[key] = val
    return _rpc("updateTask", params)


@mcp.tool()
def kanboard_move_task(
    ctx: Context,
    project_id: int,
    task_id: int,
    column_id: int,
    position: int = 1,
    swimlane_id: int = 1,
) -> str:
    """Move a task to another column, position, or swimlane inside the same board."""
    return _rpc(
        "moveTaskPosition",
        {
            "project_id": project_id,
            "task_id": task_id,
            "column_id": column_id,
            "position": position,
            "swimlane_id": swimlane_id,
        },
    )


@mcp.tool()
def kanboard_open_task(ctx: Context, task_id: int) -> str:
    """Reopen a closed Kanboard task."""
    return _rpc("openTask", {"task_id": task_id})


@mcp.tool()
def kanboard_close_task(ctx: Context, task_id: int) -> str:
    """Close a Kanboard task."""
    return _rpc("closeTask", {"task_id": task_id})


@mcp.tool()
def kanboard_duplicate_task(
    ctx: Context,
    task_id: int,
    project_id: int,
    swimlane_id: Optional[int] = None,
    column_id: Optional[int] = None,
    category_id: Optional[int] = None,
    owner_id: Optional[int] = None,
) -> str:
    """Duplicate a task into a target project."""
    params: Dict[str, Any] = {"task_id": task_id, "project_id": project_id}
    for key, val in (
        ("swimlane_id", swimlane_id),
        ("column_id", column_id),
        ("category_id", category_id),
        ("owner_id", owner_id),
    ):
        if val is not None:
            params[key] = val
    return _rpc("duplicateTaskToProject", params)


# --- Comments, Subtasks, Tags, Links & Metadata ---


@mcp.tool()
def kanboard_add_comment(ctx: Context, task_id: int, user_id: int, content: str) -> str:
    """Add a Markdown comment to a Kanboard task."""
    return _rpc("createComment", {"task_id": task_id, "user_id": user_id, "content": content})


@mcp.tool()
def kanboard_add_subtask(ctx: Context, task_id: int, title: str, user_id: Optional[int] = None) -> str:
    """Add a subtask to a Kanboard task."""
    params: Dict[str, Any] = {"task_id": task_id, "title": title}
    if user_id is not None:
        params["user_id"] = user_id
    return _rpc("createSubtask", params)


@mcp.tool()
def kanboard_set_task_tags(ctx: Context, project_id: int, task_id: int, tags: List[str]) -> str:
    """Set the list of tags on a task."""
    return _rpc("setTaskTags", [project_id, task_id, tags])


@mcp.tool()
def kanboard_link_tasks(ctx: Context, task_id: int, opposite_task_id: int, link_id: int) -> str:
    """Create an internal link between two tasks."""
    return _rpc(
        "createTaskLink",
        {"task_id": task_id, "opposite_task_id": opposite_task_id, "link_id": link_id},
    )


@mcp.tool()
def kanboard_add_external_link(
    ctx: Context,
    task_id: int,
    url: str,
    dependency: str = "related",
    link_type: str = "weblink",
    title: str = "",
) -> str:
    """Attach an external link to a task."""
    return _rpc(
        "createExternalTaskLink",
        {"task_id": task_id, "url": url, "dependency": dependency, "type": link_type, "title": title},
    )


@mcp.tool()
def kanboard_get_task_metadata(ctx: Context, task_id: int) -> str:
    """Retrieve all key/value metadata attached to a task."""
    return _rpc("getTaskMetadata", [task_id])


@mcp.tool()
def kanboard_save_task_metadata(ctx: Context, task_id: int, values: Dict[str, str]) -> str:
    """Save key/value metadata pairs onto a task."""
    return _rpc("saveTaskMetadata", [task_id, values])


# --- Users & Permissions ---


@mcp.tool()
def kanboard_get_me(ctx: Context) -> str:
    """Get the current authenticated user profile (User API only, not 'jsonrpc')."""
    return _rpc("getMe")


@mcp.tool()
def kanboard_get_my_projects(ctx: Context) -> str:
    """List projects for the authenticated user (User API only, not 'jsonrpc')."""
    return _rpc("getMyProjects")


@mcp.tool()
def kanboard_get_users(ctx: Context) -> str:
    """List all Kanboard users."""
    return _rpc("getAllUsers")


@mcp.tool()
def kanboard_add_project_user(
    ctx: Context,
    project_id: int,
    user_id: int,
    role: str = "project-member",
) -> str:
    """Add a user to a project with a given role (e.g. 'project-manager', 'project-member')."""
    return _rpc("addProjectUser", [project_id, user_id, role])


# --- Batch & Raw JSON-RPC 2.0 ---


@mcp.tool()
def kanboard_batch_rpc(ctx: Context, calls_json: str) -> str:
    """Execute a JSON-RPC 2.0 batch array: '[{\"method\": \"getAllProjects\"}, ...]'."""
    try:
        calls = json.loads(calls_json)
        return _format_result(get_kanboard_client().call_batch(calls))
    except Exception as exc:
        return f"Error: {exc}"


@mcp.tool()
def kanboard_rpc(ctx: Context, method: str, params_json: str = "{}") -> str:
    """Call any Kanboard v1 JSON-RPC 2.0 procedure directly (params_json as JSON object or array)."""
    try:
        parsed_params = json.loads(params_json) if params_json.strip() else None
        return _format_result(get_kanboard_client().call(method, parsed_params))
    except Exception as exc:
        return f"Error: {exc}"


def main() -> None:
    """Run the Kanboard MCP server over stdio or Streamable HTTP."""
    import argparse

    parser = argparse.ArgumentParser(description="Kanboard v1 JSON-RPC 2.0 MCP Server")
    parser.add_argument("--transport", choices=["stdio", "streamable-http"], default="stdio")
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=8092)
    args = parser.parse_args()
    if args.transport == "streamable-http":
        mcp.settings.host = args.host
        mcp.settings.port = args.port
        mcp.run(transport="streamable-http")
    else:
        mcp.run()


if __name__ == "__main__":
    main()

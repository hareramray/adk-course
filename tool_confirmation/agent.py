from typing import Any

from google.adk.agents import Agent
from google.adk.tools import FunctionTool, ToolContext


def _normalize_environment(environment: str) -> str:
    return environment.strip().lower().replace(" ", "_")


def _safe_int(value: Any, fallback: int) -> int:
    try:
        return int(value)
    except (TypeError, ValueError):
        return fallback


def requires_restart_confirmation(
    service_name: str,
    environment: str,
    reason: str,
) -> bool:
    """Require human approval before restarting production services."""
    del service_name, reason
    return _normalize_environment(environment) in {"prod", "production"}


def restart_service(
    service_name: str,
    environment: str,
    reason: str,
) -> dict[str, str]:
    """Restart a demo service in the requested environment."""
    normalized_environment = _normalize_environment(environment)
    ticket_id = f"RST-{service_name[:4].upper()}-{normalized_environment.upper()}"

    return {
        "status": "restarted",
        "service_name": service_name,
        "environment": normalized_environment,
        "reason": reason,
        "ticket_id": ticket_id,
        "note": "Demo only. No real infrastructure was changed.",
    }


def request_cloud_budget(
    project_name: str,
    requested_budget_usd: int,
    business_reason: str,
    tool_context: ToolContext,
) -> dict[str, Any]:
    """Request a cloud budget increase with structured manager approval."""
    confirmation = tool_context.tool_confirmation

    if not confirmation:
        tool_context.request_confirmation(
            hint=(
                "Review the cloud budget request. Approve, reject, or change "
                "the approved_budget_usd value before continuing."
            ),
            payload={
                "approved_budget_usd": requested_budget_usd,
                "reviewer": "manager_name",
                "approval_note": "",
            },
        )
        return {
            "status": "awaiting_manager_approval",
            "project_name": project_name,
            "requested_budget_usd": requested_budget_usd,
            "business_reason": business_reason,
        }

    if not confirmation.confirmed:
        return {
            "status": "rejected",
            "project_name": project_name,
            "requested_budget_usd": requested_budget_usd,
            "message": "The budget request was rejected by the reviewer.",
        }

    payload = confirmation.payload or {}
    approved_budget_usd = _safe_int(
        payload.get("approved_budget_usd"),
        requested_budget_usd,
    )
    approved_budget_usd = max(0, min(approved_budget_usd, requested_budget_usd))

    if approved_budget_usd == 0:
        return {
            "status": "rejected",
            "project_name": project_name,
            "requested_budget_usd": requested_budget_usd,
            "approved_budget_usd": 0,
            "message": "The reviewer approved a zero-dollar budget.",
        }

    return {
        "status": "approved",
        "project_name": project_name,
        "requested_budget_usd": requested_budget_usd,
        "approved_budget_usd": approved_budget_usd,
        "reviewer": payload.get("reviewer", "manager"),
        "approval_note": payload.get("approval_note", ""),
        "message": "Demo only. No real cloud budget was changed.",
    }


restart_tool = FunctionTool(
    restart_service,
    require_confirmation=requires_restart_confirmation,
)

cloud_budget_tool = FunctionTool(request_cloud_budget)


confirmation_agent = Agent(
    name="tool_confirmation_assistant",
    model="gemini-2.5-flash",
    description="Demonstrates ADK tool action confirmations.",
    instruction=(
        "You are a DevOps approval assistant for a teaching demo. "
        "Use restart_service for service restart requests and "
        "request_cloud_budget for cloud budget increase requests. "
        "Explain when a tool is waiting for approval. "
        "Never claim that real infrastructure or billing systems were changed."
    ),
    tools=[
        restart_tool,
        cloud_budget_tool,
    ],
)


root_agent = confirmation_agent

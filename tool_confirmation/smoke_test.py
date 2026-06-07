from agent import (
    cloud_budget_tool,
    request_cloud_budget,
    requires_restart_confirmation,
    restart_service,
    restart_tool,
    root_agent,
)


class FakeContext:
    def __init__(self):
        self.tool_confirmation = None
        self.requested_confirmation = None

    def request_confirmation(self, *, hint=None, payload=None):
        self.requested_confirmation = {
            "hint": hint,
            "payload": payload,
        }


def main() -> None:
    tool_names = [tool.name for tool in root_agent.tools]

    assert tool_names == ["restart_service", "request_cloud_budget"]
    assert restart_tool.name == "restart_service"
    assert cloud_budget_tool.name == "request_cloud_budget"
    assert requires_restart_confirmation(
        "billing-api",
        "production",
        "deploy safety check",
    )
    assert not requires_restart_confirmation(
        "billing-api",
        "staging",
        "deploy safety check",
    )

    restart_result = restart_service(
        "billing-api",
        "staging",
        "deploy safety check",
    )
    assert restart_result["status"] == "restarted"
    assert restart_result["note"].startswith("Demo only")

    fake_context = FakeContext()
    budget_result = request_cloud_budget(
        "video-rendering",
        2500,
        "extra render capacity for a launch video",
        fake_context,
    )
    assert budget_result["status"] == "awaiting_manager_approval"
    assert fake_context.requested_confirmation["payload"] == {
        "approved_budget_usd": 2500,
        "reviewer": "manager_name",
        "approval_note": "",
    }

    print("tool_confirmation smoke test passed")


if __name__ == "__main__":
    main()

# ADK Tool Confirmation Demo

This folder demonstrates ADK action confirmations for custom tools.

The agent is a simulated DevOps assistant with two tools:

- `restart_service`: uses `FunctionTool(..., require_confirmation=...)` to ask for approval only when the environment is production.
- `request_cloud_budget`: uses `ToolContext.request_confirmation(...)` to ask for structured approval data before continuing.

All actions are simulated. No infrastructure, billing, or cloud budget changes are made.

## Files

```text
tool_confirmation/
|-- .env.example
|-- README.md
|-- __init__.py
|-- agent.py
`-- smoke_test.py
```

## Run the Smoke Test

From the project root:

```powershell
.\.venv\Scripts\python.exe .\tool_confirmation\smoke_test.py
```

This verifies that the agent imports, exposes both tools, and requests structured confirmation for the cloud budget flow.

## Run in ADK Web

The web UI is the clearest way to demonstrate confirmations because it shows the approval dialog.

```powershell
.\.venv\Scripts\adk.exe web .
```

Then select `tool_confirmation` in the ADK web UI.

## Demo Prompts

Staging restart, no confirmation expected:

```text
Restart the billing-api service in staging because I deployed a patch.
```

Production restart, confirmation expected:

```text
Restart the billing-api service in production because it is stuck after a deploy.
```

Structured budget approval, confirmation with payload expected:

```text
Increase the cloud budget for the video-rendering project to 2500 USD because the launch video needs extra render capacity.
```

When the budget confirmation dialog appears, change `approved_budget_usd` to a smaller number such as `1500` to show that the tool resumes with reviewer-provided data.


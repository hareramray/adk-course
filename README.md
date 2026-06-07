# Google ADK Course Demo Agents

This repository contains small, focused Google Agent Development Kit (ADK)
examples for demonstrating common agent configuration patterns in a course or
YouTube walkthrough.

The project currently includes five separate ADK agent folders:

- `my_agent`: personalized instructions with session state templating
- `structured_output`: clean typed JSON responses with `output_schema`
- `gen_config`: behavior tuning with `generate_content_config`
- `tool_confirmation`: human approval flows for custom tools
- `returns_example`: custom tool return values with dicts and bare values

Each folder is intentionally independent so that each concept can be shown in a
short, isolated demo.

## Project Structure

```text
adk-course/
|-- .venv/
|-- .gitignore
|-- README.md
|-- my_agent/
|   |-- .env
|   |-- __init__.py
|   `-- agent.py
|-- structured_output/
|   |-- .env
|   |-- __init__.py
|   `-- agent.py
|-- gen_config/
|   |-- .env
|   |-- __init__.py
|   `-- agent.py
|-- tool_confirmation/
|   |-- .env.example
|   |-- README.md
|   |-- __init__.py
|   |-- agent.py
|   `-- smoke_test.py
`-- returns_example/
    |-- README.md
    |-- __init__.py
    |-- agent.py
    |-- returns_example.py
    `-- smoke_test.py
```

The `.env` files are ignored by Git and should contain local credentials or
environment settings only. Do not commit API keys or cloud credentials.

## Prerequisites

This project assumes:

- Python is installed
- A virtual environment exists at `.venv`
- Google ADK is installed inside the virtual environment
- Your Gemini or Google AI credentials are configured through `.env` files or
  shell environment variables

Typical setup on Windows PowerShell:

```powershell
python -m venv .venv
.\.venv\Scripts\activate
pip install google-adk
```

If dependencies are already installed, activate the virtual environment:

```powershell
.\.venv\Scripts\activate
```

You can verify the ADK CLI is available:

```powershell
.\.venv\Scripts\adk.exe --help
```

## Running Agents

Run any demo from the project root:

```powershell
.\.venv\Scripts\adk.exe run <agent_folder> "<prompt>"
```

For example:

```powershell
.\.venv\Scripts\adk.exe run gen_config "A smart water bottle for busy professionals"
```

You can also launch the ADK web UI for the whole workspace:

```powershell
.\.venv\Scripts\adk.exe web .
```

Then open the local URL printed by the CLI.

## Demo 1: Personalize with State Templating

Folder:

```text
my_agent/
```

Main file:

```text
my_agent/agent.py
```

This demo shows how ADK substitutes values from session state directly into an
agent instruction.

The agent instruction contains placeholders:

```python
"You are a travel assistant for {user_name}. "
"Plan a practical trip to {destination}. "
```

At runtime, ADK replaces `{user_name}` and `{destination}` with values from the
session state.

### Run the State Templating Demo

PowerShell command:

```powershell
.\.venv\Scripts\adk.exe run my_agent --state '{\"user_name\":\"Maya\",\"destination\":\"Tokyo\"}' "Create a 3-day itinerary with food recommendations and local transport tips"
```

The user prompt does not mention `Maya` or `Tokyo`. Those values come from
session state:

```json
{
  "user_name": "Maya",
  "destination": "Tokyo"
}
```

Expected behavior:

- The agent responds as a travel assistant for Maya
- The agent plans around Tokyo
- The prompt stays clean because personalization comes from state

### Why the Backslashes Are Needed in PowerShell

On this Windows PowerShell setup, passing plain JSON to a native executable can
strip the double quotes before ADK receives the argument.

This may fail:

```powershell
--state '{"user_name":"Maya","destination":"Tokyo"}'
```

This preserves the JSON quotes:

```powershell
--state '{\"user_name\":\"Maya\",\"destination\":\"Tokyo\"}'
```

If ADK reports:

```text
Invalid JSON for --state: Expecting property name enclosed in double quotes
```

use the escaped form above.

### Function-Based Dynamic Instructions

The same file also includes a function-based instruction example:

```python
def build_instruction(ctx: ReadonlyContext) -> str:
    tier = ctx.state.get("tier", "free")
    extra = (
        "Suggest premium upgrades where they add clear value."
        if tier == "pro"
        else ""
    )
    return f"You are a travel assistant. {extra}"
```

Use a function when the instruction needs logic, defaults, branching, or derived
values.

To demonstrate this version, change:

```python
root_agent = travel_agent
```

to:

```python
root_agent = travel_pro
```

Then run:

```powershell
.\.venv\Scripts\adk.exe run my_agent --state '{\"tier\":\"pro\"}' "Plan a weekend trip to Paris"
```

Expected behavior:

- With `tier` set to `pro`, the agent suggests premium upgrades
- With no `tier` or with `tier` set to `free`, the extra premium instruction is
  omitted

## Demo 2: Force Clean JSON with `output_schema`

Folder:

```text
structured_output/
```

Main file:

```text
structured_output/agent.py
```

This demo shows how to force an agent response into a typed JSON structure using
Pydantic and ADK's `output_schema`.

The schema is:

```python
class CountryInfo(BaseModel):
    capital: str = Field(description="The capital city")
    population: int = Field(description="Approximate population")
    languages: list[str] = Field(description="Official languages")
    currency: str = Field(description="Currency code, for example JPY")
```

The agent uses:

```python
output_schema=CountryInfo
output_key="country"
```

`output_schema` tells the model the exact response shape required.

`output_key` saves the structured result into session state under the key
`country`.

### Run the Structured Output Demo

```powershell
.\.venv\Scripts\adk.exe run structured_output "Give me country info for Japan"
```

More prompt examples:

```powershell
.\.venv\Scripts\adk.exe run structured_output "Brazil"
```

```powershell
.\.venv\Scripts\adk.exe run structured_output "Return country info for Canada"
```

Expected response shape:

```json
{
  "capital": "Tokyo",
  "population": 124000000,
  "languages": ["Japanese"],
  "currency": "JPY"
}
```

The exact values may vary slightly for approximate population, but the shape
should match the schema.

### Why This Matters

Without structured output, a model may return prose:

```text
Japan's capital is Tokyo. Its population is around...
```

That is fine for chat, but harder to parse in an application.

With `output_schema`, the response is designed for direct parsing:

```python
data = CountryInfo.model_validate_json(response_text)
```

Use this pattern when building:

- APIs
- dashboards
- form extractors
- database writers
- automation workflows
- agents that pass data to another system

## Demo 3: Tune Behavior with `generate_content_config`

Folder:

```text
gen_config/
```

Main file:

```text
gen_config/agent.py
```

This demo shows how to tune model behavior using `GenerateContentConfig`.

The agent is a creative tagline writer:

```python
creative_writer = Agent(
    name="creative_writer",
    model="gemini-2.5-flash",
    instruction=(
        "Write a punchy product tagline. "
        "Keep it short, memorable, and ready for an ad campaign."
    ),
    generate_content_config=types.GenerateContentConfig(
        temperature=0.9,
        max_output_tokens=256,
        top_p=0.95,
        top_k=40,
        stop_sequences=["END"],
    ),
)
```

### Run the Generation Config Demo

```powershell
.\.venv\Scripts\adk.exe run gen_config "A smart water bottle that reminds busy professionals to drink more water"
```

More prompt examples:

```powershell
.\.venv\Scripts\adk.exe run gen_config "An AI note-taking app for students"
```

```powershell
.\.venv\Scripts\adk.exe run gen_config "Noise-canceling headphones for remote workers"
```

```powershell
.\.venv\Scripts\adk.exe run gen_config "A fitness app that creates 10-minute home workouts"
```

Expected behavior:

- Short marketing-style taglines
- More creative variation due to higher temperature
- Output length capped by `max_output_tokens`

### Configuration Breakdown

`temperature=0.9`

Controls randomness. Higher values produce more creative and varied output.
Lower values produce more focused and predictable output.

For factual tasks, try:

```python
temperature=0.1
```

For creative tasks, try:

```python
temperature=0.8
```

or:

```python
temperature=0.9
```

`max_output_tokens=256`

Caps the maximum response length. This is useful for:

- controlling cost
- keeping responses concise
- preventing long generations in demos

`top_p=0.95`

Uses nucleus sampling. The model considers tokens from the most likely group
whose combined probability is around `0.95`.

`top_k=40`

Limits the number of candidate tokens considered at each step.

`stop_sequences=["END"]`

Stops generation if the model emits the sequence `END`.

This is useful when:

- you need to stop before a delimiter
- you are generating sections
- you are building controlled text formats

## Demo 4: Pause Tools with Action Confirmation

Folder:

```text
tool_confirmation/
```

Main file:

```text
tool_confirmation/agent.py
```

This demo shows how an ADK tool can pause before completing a risky or
reviewable action.

The folder includes two confirmation patterns:

- `restart_service`: uses `FunctionTool(..., require_confirmation=...)` for a
  simple yes or no approval before production restarts
- `request_cloud_budget`: uses `ToolContext.request_confirmation(...)` to ask
  for structured approval data such as an approved budget and reviewer note

All actions are simulated, so this is safe to show in a tutorial.

### Run the Tool Confirmation Demo

The ADK web UI is the clearest way to demonstrate this feature because it shows
the confirmation dialog.

```powershell
.\.venv\Scripts\adk.exe web .
```

Then select `tool_confirmation` in the web UI.

Try these prompts:

```text
Restart the billing-api service in staging because I deployed a patch.
```

```text
Restart the billing-api service in production because it is stuck after a deploy.
```

```text
Increase the cloud budget for the video-rendering project to 2500 USD because the launch video needs extra render capacity.
```

Expected behavior:

- staging restart completes without confirmation
- production restart requests a yes or no confirmation
- cloud budget request asks for structured manager approval data

### Verify the Tool Confirmation Demo

This smoke test imports the demo and checks the local confirmation logic without
calling Gemini:

```powershell
.\.venv\Scripts\python.exe .\tool_confirmation\smoke_test.py
```

## Demo 5: Return Dicts vs Bare Values from Tools

Folder:

```text
returns_example/
```

Main files:

```text
returns_example/returns_example.py
returns_example/agent.py
```

This demo shows what tool functions return to ADK.

The `get_weather` tool returns a labeled dictionary:

```python
def get_weather(city: str) -> dict:
    """Current weather for a city."""
    return {
        "status": "success",
        "city": city,
        "temp_c": 21,
        "summary": "Sunny, light breeze.",
    }
```

The `celsius_to_f` tool returns a bare float:

```python
def celsius_to_f(c: float) -> float:
    """Converts Celsius to Fahrenheit."""
    return c * 9 / 5 + 32
```

Dictionary returns are recommended for most app-facing tools because they are
self-describing and easier to parse, log, test, and pass to other systems.

Bare values are still useful for small utilities where the meaning is obvious.

### Run the Returns Demo

```powershell
.\.venv\Scripts\adk.exe run returns_example "What is the weather in London?"
```

```powershell
.\.venv\Scripts\adk.exe run returns_example "Convert 21 Celsius to Fahrenheit"
```

### Verify the Returns Demo

```powershell
.\.venv\Scripts\python.exe .\returns_example\smoke_test.py
```

## Suggested YouTube Demo Flow

Use the demos in this order:

1. Start with `my_agent` to show simple personalization.
2. Explain that state is useful for user profile data, app settings, account
   tier, destination, locale, or workflow context.
3. Switch to `structured_output` to show how agents can return clean JSON for
   real applications.
4. Show the Pydantic schema and explain that the app can parse the result
   directly.
5. Switch to `gen_config` to show how the same model can behave differently
   depending on generation settings.
6. Change `temperature` from `0.9` to `0.1` and rerun the same prompt to compare
   creative versus focused output.
7. Switch to `tool_confirmation` in ADK web to show a tool call pausing for
   approval.
8. Compare simple yes or no confirmation with structured confirmation payloads.
9. Switch to `returns_example` to show why labeled dictionary returns are easier
   to consume than bare values.

## Common Commands

Check ADK CLI:

```powershell
.\.venv\Scripts\adk.exe --help
```

Run the state demo:

```powershell
.\.venv\Scripts\adk.exe run my_agent --state '{\"user_name\":\"Maya\",\"destination\":\"Tokyo\"}' "Create a 3-day itinerary"
```

Run the structured JSON demo:

```powershell
.\.venv\Scripts\adk.exe run structured_output "Give me country info for India"
```

Run the generation settings demo:

```powershell
.\.venv\Scripts\adk.exe run gen_config "A premium backpack for digital nomads"
```

Verify the tool confirmation demo:

```powershell
.\.venv\Scripts\python.exe .\tool_confirmation\smoke_test.py
```

Run the returns demo:

```powershell
.\.venv\Scripts\adk.exe run returns_example "What is the weather in London?"
```

Verify the returns demo:

```powershell
.\.venv\Scripts\python.exe .\returns_example\smoke_test.py
```

Start ADK web UI:

```powershell
.\.venv\Scripts\adk.exe web .
```

## ADK Folder Convention

Each ADK agent folder includes:

```text
agent.py
__init__.py
```

ADK looks for a `root_agent` object in `agent.py`.

For example:

```python
root_agent = creative_writer
```

This allows the CLI to run the folder directly:

```powershell
.\.venv\Scripts\adk.exe run gen_config "Your prompt"
```

## Environment Files

Each demo folder can have its own `.env` file:

```text
my_agent/.env
structured_output/.env
gen_config/.env
tool_confirmation/.env
returns_example/.env
```

This is useful when running demos independently in ADK.

Common environment values may include provider credentials, API keys, project
IDs, or model configuration. Keep these files private.

The `.gitignore` already ignores:

```text
.env
```

so secrets are not committed.

## Troubleshooting

### `Invalid JSON for --state`

Use escaped JSON quotes in PowerShell:

```powershell
.\.venv\Scripts\adk.exe run my_agent --state '{\"user_name\":\"Maya\",\"destination\":\"Tokyo\"}' "Create a 3-day itinerary"
```

### Experimental Credential Warning

You may see a warning similar to:

```text
[EXPERIMENTAL] InMemoryCredentialService
```

This warning comes from ADK internals. It is not the same as an agent failure.
If the agent continues running, you can ignore it during the demo.

### Missing Credentials

If ADK cannot call the model, check:

- the correct `.env` file exists for the agent folder you are running
- the virtual environment is activated
- credentials are valid
- the model name is available for your account

### Import Errors

If Python cannot import `google.adk`, install ADK in the active environment:

```powershell
pip install google-adk
```

Then verify:

```powershell
.\.venv\Scripts\python.exe -c "from google.adk.agents import Agent; print('ADK import ok')"
```

## Extending the Demos

Ideas for additional folders:

- `memory_agent`: demonstrate session and memory behavior
- `callbacks_agent`: demonstrate before and after callbacks
- `multi_agent`: demonstrate sub-agents and delegation
- `eval_agent`: demonstrate ADK evals

Recommended naming pattern:

```text
concept_name/
|-- __init__.py
`-- agent.py
```

Keep each demo small and focused so it is easy to explain on camera.

## Security Notes

- Do not commit `.env` files.
- Do not show API keys during screen recording.
- Avoid printing environment variables in tutorials.
- Use demo accounts or restricted keys when recording public content.
- Rotate any key that accidentally appears in a video, screenshot, or commit.

## Summary

This workspace demonstrates five practical ADK patterns:

- state templating for personalized instructions
- `output_schema` for reliable JSON
- `generate_content_config` for response behavior tuning
- tool confirmation for human approval before sensitive actions
- tool return values using dictionaries and bare values

Together, these examples show how to move from a basic chatbot toward an agent
that is personalized, parseable, configurable, and safer around sensitive tool
calls and tool outputs.

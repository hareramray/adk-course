# ADK Returns Example

This folder demonstrates how ADK tools handle two common return styles:

- a labeled `dict`
- a bare value

The example code lives in `returns_example.py`:

```python
def get_weather(city: str) -> dict:
    """Current weather for a city."""
    return {
        "status": "success",
        "city": city,
        "temp_c": 21,
        "summary": "Sunny, light breeze.",
    }


def celsius_to_f(c: float) -> float:
    """Converts Celsius to Fahrenheit."""
    return c * 9 / 5 + 32
```

## Why Dict Returns Are Recommended

`get_weather` returns a labeled dictionary:

```json
{
  "status": "success",
  "city": "London",
  "temp_c": 21,
  "summary": "Sunny, light breeze."
}
```

This is easier for the model, logs, and downstream application code to interpret
because every value has a clear name.

## Bare Values Still Work

`celsius_to_f` returns only a number:

```text
69.8
```

ADK can still use the tool result, but a bare value carries less context than a
labeled dictionary.

Use bare values for tiny utilities. Use dictionaries for anything that might be
shown to a user, stored, logged, tested, or passed to another system.

## Files

```text
returns_example/
|-- README.md
|-- __init__.py
|-- agent.py
|-- returns_example.py
`-- smoke_test.py
```

## Run the Smoke Test

From the project root:

```powershell
.\.venv\Scripts\python.exe .\returns_example\smoke_test.py
```

This validates the two tool functions without calling Gemini.

## Run the Agent

From the project root:

```powershell
.\.venv\Scripts\adk.exe run returns_example "What is the weather in London?"
```

Try the bare-value tool:

```powershell
.\.venv\Scripts\adk.exe run returns_example "Convert 21 Celsius to Fahrenheit"
```

## What to Explain on Camera

Show `get_weather` first because the dictionary labels make the returned data
self-describing.

Then show `celsius_to_f` to explain that simple tools can return a bare value,
but app-facing tools usually benefit from structured dictionary output.

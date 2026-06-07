from google.adk.agents import Agent

from .returns_example import celsius_to_f, get_weather


returns_agent = Agent(
    name="returns_example_agent",
    model="gemini-2.5-flash",
    description="Demonstrates dict returns versus bare value returns in ADK tools.",
    instruction=(
        "You are a teaching assistant for an ADK tools demo. "
        "Use get_weather when the user asks for weather. "
        "Use celsius_to_f when the user asks for a temperature conversion. "
        "Explain that get_weather returns a labeled dictionary, while "
        "celsius_to_f returns a bare float that ADK wraps in the tool response."
    ),
    tools=[
        get_weather,
        celsius_to_f,
    ],
)


root_agent = returns_agent

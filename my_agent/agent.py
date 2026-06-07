from google.adk.agents import Agent
from google.adk.agents.readonly_context import ReadonlyContext


# Option A: ADK replaces {state_key} values from session state at runtime.
travel_agent = Agent(
    name="travel_assistant",
    model="gemini-2.5-flash",
    description="A travel assistant personalized with session state.",
    instruction=(
        "You are a travel assistant for {user_name}. "
        "Plan a practical trip to {destination}. "
        "Keep the itinerary clear, useful, and personalized."
    ),
)


# Option B: use a function when the instruction needs conditional logic.
def build_instruction(ctx: ReadonlyContext) -> str:
    tier = ctx.state.get("tier", "free")
    extra = (
        "Suggest premium upgrades where they add clear value."
        if tier == "pro"
        else ""
    )
    return f"You are a travel assistant. {extra}"


travel_pro = Agent(
    name="travel_pro",
    model="gemini-2.5-flash",
    description="A travel assistant with logic-based dynamic instructions.",
    instruction=build_instruction,
)


# ADK looks for root_agent when running this package.
root_agent = travel_agent

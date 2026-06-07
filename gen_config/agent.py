from google.adk.agents import Agent
from google.genai import types


creative_writer = Agent(
    name="creative_writer",
    model="gemini-2.5-flash",
    description="Shows how generation settings tune model behavior.",
    instruction=(
        "Write a punchy product tagline. "
        "Keep it short, memorable, and ready for an ad campaign."
    ),
    generate_content_config=types.GenerateContentConfig(
        temperature=0.9,  # Higher values make output more creative.
        max_output_tokens=256,  # Caps response length and cost.
        top_p=0.95,  # Nucleus sampling.
        top_k=40,  # Limits candidate tokens.
        stop_sequences=["END"],  # Stops generation when this appears.
    ),
)


root_agent = creative_writer

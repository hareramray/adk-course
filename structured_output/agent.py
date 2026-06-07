from pydantic import BaseModel, Field

from google.adk.agents import Agent


class CountryInfo(BaseModel):
    capital: str = Field(description="The capital city")
    population: int = Field(description="Approximate population")
    languages: list[str] = Field(description="Official languages")
    currency: str = Field(description="Currency code, for example JPY")


country_info_agent = Agent(
    name="country_info",
    model="gemini-2.5-flash",
    description="Returns country facts as schema-valid JSON.",
    instruction=(
        "Given a country, return its capital, approximate population, "
        "official languages, and ISO currency code. "
        "Return only data that matches the provided schema."
    ),
    output_schema=CountryInfo,
    output_key="country",
)


root_agent = country_info_agent

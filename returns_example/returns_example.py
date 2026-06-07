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

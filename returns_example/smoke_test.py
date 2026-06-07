from returns_example import celsius_to_f, get_weather


def main() -> None:
    weather = get_weather("London")
    fahrenheit = celsius_to_f(21)

    assert weather == {
        "status": "success",
        "city": "London",
        "temp_c": 21,
        "summary": "Sunny, light breeze.",
    }
    assert fahrenheit == 69.8

    print("returns_example smoke test passed")


if __name__ == "__main__":
    main()

from agents import Agent, function_tool, Runner
from my_confg.gemini_confg import MODEL, weather_api_key
import requests

@function_tool
def get_weather(location: str) -> str:
    """
    Gets current weather and 3-day forecast using WeatherAPI.
    """
    base_url = "http://api.weatherapi.com/v1/forecast.json"
    params = {
        "key": weather_api_key,
        "q": location,
        "days": 3,
        "aqi": "yes",
        "alerts": "yes"
    }

    try:
        response = requests.get(base_url, params=params)
        response.raise_for_status()
        data = response.json()

        location_info = data["location"]
        current = data["current"]
        forecast_days = data["forecast"]["forecastday"]

        city = location_info["name"]
        country = location_info["country"]
        temp_c = current["temp_c"]
        condition = current["condition"]["text"]

        forecast_summary = "\n".join(
            [
                f"- {day['date']}: {day['day']['condition']['text']}, "
                f"High: {day['day']['maxtemp_c']}°C, Low: {day['day']['mintemp_c']}°C"
                for day in forecast_days
            ]
        )

        return (
            f"Weather for {city}, {country}:\n"
            f"Current: {temp_c}°C, {condition}\n"
            f"Forecast:\n{forecast_summary}"
        )

    except requests.exceptions.RequestException as e:
        return f"Failed to fetch weather data: {e}"
    except KeyError:
        return f"Invalid response from weather service for location: {location}"

def main():
    print("")
    print("Welcome to the Weather Tool!")
    print("")
    print("You can ask me about the weather in any city.")
    print("")
    print("Type 'exit' or 'quit' to quit the program.")
    print("")

    agent = Agent(
        name="Weather Tool Bot",
        instructions="You are a weather agent. Use the weather tool to get the weather information.",
        model=MODEL,
        tools=[get_weather],
    )

    while True:
        user_question = input("You :> = ")
        if user_question.lower() in ["exit", "quit"]:
            print("Goodbye!")
            break

        result = Runner.run_sync(agent, user_question)
        print("Answer:", result.final_output)

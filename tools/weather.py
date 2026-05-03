import os
import requests
import logging
from config import WEATHER_API_KEY

logger = logging.getLogger(__name__)

BASE_URL = "https://api.openweathermap.org/data/2.5/weather"


def get_weather(city: str) -> dict:
    """
    Fetch current weather for a city.

    Args:
        city: City name string (e.g., "London", "New York").

    Returns:
        Dict with temperature, feels_like, humidity, wind_speed, description, country.

    Raises:
        ValueError: If city is not found.
        RuntimeError: If API key is missing or request fails.
    """
    if not WEATHER_API_KEY:
        raise RuntimeError("WEATHER_API_KEY is not set in .env file.")

    params = {
        "q": city,
        "appid": WEATHER_API_KEY,
        "units": "metric",
    }

    try:
        response = requests.get(BASE_URL, params=params, timeout=8)
        data = response.json()

        if response.status_code == 404:
            raise ValueError(f"City '{city}' not found. Check the spelling.")
        if response.status_code == 401:
            raise RuntimeError("Invalid WEATHER_API_KEY. Please check your .env file.")
        if response.status_code != 200:
            raise RuntimeError(f"Weather API error {response.status_code}: {data.get('message', 'Unknown error')}")

        return {
            "city":         data["name"],
            "country":      data["sys"]["country"],
            "temperature":  f"{data['main']['temp']}°C",
            "feels_like":   f"{data['main']['feels_like']}°C",
            "humidity":     f"{data['main']['humidity']}%",
            "wind_speed":   f"{data['wind']['speed']} m/s",
            "description":  data["weather"][0]["description"].title(),
            "visibility":   f"{data.get('visibility', 'N/A')} m",
        }

    except requests.Timeout:
        raise RuntimeError(f"Weather API timed out for city: {city}")
    except requests.RequestException as e:
        raise RuntimeError(f"Weather API request failed: {e}")

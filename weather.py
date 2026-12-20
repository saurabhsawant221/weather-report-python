"""weather.py: today's weather for any city, from the free Open-Meteo service. It needs no API key.

    python weather.py Pune
    python weather.py "Leh, India"               a country or state after a comma narrows the search
    python weather.py                            asks for the city
    python weather.py Pune --saved data/saved    the saved answers in data/saved instead of the internet

Done for you: the addresses and settings, Place, the weather-code names and main().
Yours: TODO 1 to TODO 5. Run "python check.py" after each one.

Every function that talks to the internet takes get=requests.get. The program uses the real requests.get;
check.py and --saved pass a stand-in that answers from saved files, so they work without the internet.
"""
from __future__ import annotations

import argparse
import sys
from dataclasses import dataclass
from datetime import date

import requests

from offline import saved_answers

GEOCODING_URL = 'https://geocoding-api.open-meteo.com/v1/search'
FORECAST_URL = 'https://api.open-meteo.com/v1/forecast'
TIMEOUT = 10            # seconds to wait for an answer before giving up
CURRENT = ['temperature_2m', 'relative_humidity_2m', 'wind_speed_10m', 'weather_code']
DAILY = ['temperature_2m_max', 'temperature_2m_min', 'precipitation_probability_max', 'wind_speed_10m_max',
         'weather_code']

# WMO weather codes, as Open-Meteo's documentation lists them.
WEATHER_CODES = {
    0: 'clear sky', 1: 'mainly clear', 2: 'partly cloudy', 3: 'overcast', 45: 'fog', 48: 'depositing rime fog',
    51: 'light drizzle', 53: 'moderate drizzle', 55: 'dense drizzle', 56: 'light freezing drizzle',
    57: 'dense freezing drizzle', 61: 'slight rain', 63: 'moderate rain', 65: 'heavy rain',
    66: 'light freezing rain', 67: 'heavy freezing rain', 71: 'slight snowfall', 73: 'moderate snowfall',
    75: 'heavy snowfall', 77: 'snow grains', 80: 'slight rain showers', 81: 'moderate rain showers',
    82: 'violent rain showers', 85: 'slight snow showers', 86: 'heavy snow showers', 95: 'thunderstorm',
    96: 'thunderstorm with slight hail', 97: 'heavy thunderstorm', 99: 'thunderstorm with heavy hail',
}


class WeatherError(Exception):
    """A problem to tell the user in plain words, instead of a Traceback."""


@dataclass
class Place:
    name: str
    region: str             # the state or province (admin1); '' when the service gives none
    country: str
    latitude: float
    longitude: float

    def label(self) -> str:
        """'Pune, Maharashtra, India', leaving out any part that is empty."""
        return ', '.join(part for part in (self.name, self.region, self.country) if part)


def describe(code) -> str:
    """A weather code in words: 0 -> 'clear sky'. Done for you."""
    return WEATHER_CODES.get(code, f'weather code {code}')


# ------------------------------------------------------------------------------ TODO 1: one request

def get_json(url: str, params: dict, get=requests.get) -> dict:
    """Send a request and safely return the JSON response."""
    try:
        response = get(url, params=params, timeout=TIMEOUT)
    except requests.exceptions.Timeout:
        raise WeatherError(
            f'The weather service did not answer within {TIMEOUT} seconds. Please try again.'
        )
    except requests.exceptions.ConnectionError:
        raise WeatherError(
            'Could not reach the weather service. Check your internet connection.'
        )
    except requests.exceptions.RequestException:
        raise WeatherError(
            'There was a problem contacting the weather service.'
        )

    if response.status_code != 200:
        try:
            body = response.json()
            reason = body.get('reason') if isinstance(body, dict) else None
        except ValueError:
            reason = None

        raise WeatherError(
            reason or f'The weather service returned HTTP {response.status_code}.'
        )

    try:
        data = response.json()
    except ValueError:
        raise WeatherError(
            'The weather service sent an answer that is not JSON.'
        )

    if not isinstance(data, dict):
        raise WeatherError(
            'The weather service sent an answer that is not JSON.'
        )

    return data


# ------------------------------------------------------------------------------ TODO 2: where is it?
def find_place(name: str, get=requests.get) -> Place:
    """Look the city up with the geocoding service and return the first (best) match as a Place.
    Send name, count 1, language 'en' and format 'json'. An empty name, or no results, raises WeatherError:
        'Please type a city name.'
        "No place called 'Pnue' was found. Check the spelling, or add the country: Pune, India." """
    name = name.strip()

    if not name:
        raise WeatherError('Please type a city name.')

    params = {
        'name': name,
        'count': 1,
        'language': 'en',
        'format': 'json'
    }

    data = get_json(GEOCODING_URL, params, get)
    results = data.get('results') or []

    if not results:
        raise WeatherError(
            f"No place called '{name}' was found. Check the spelling, or add the country: Pune, India."
        )

    result = results[0]

    return Place(
        name=result['name'],
        region=result.get('admin1', ''),
        country=result.get('country', ''),
        latitude=result['latitude'],
        longitude=result['longitude']
    )


# ------------------------------------------------------------------------------ TODO 3: the forecast
def get_forecast(place: Place, get=requests.get) -> dict:
    """Ask the forecast service for the CURRENT and DAILY values at the place, for one day, in the
    place's own time zone (timezone 'auto'). The lists go as text with commas: 'temperature_2m,...'.
    An answer without 'current' or without 'daily' raises WeatherError."""
    params = {
        'latitude': place.latitude,
        'longitude': place.longitude,
        'current': ','.join(CURRENT),
        'daily': ','.join(DAILY),
        'timezone': 'auto',
        'forecast_days': 1
    }

    data = get_json(FORECAST_URL, params, get)

    if 'current' not in data or 'daily' not in data:
        raise WeatherError(
            'The weather service did not return a forecast.'
        )

    return data


# ------------------------------------------------------------------------------ TODO 4: the report
def make_report(place: Place, data: dict) -> str:
    """The forecast as a few readable lines: the place, the weather now, today's lowest and highest
    temperature, the chance of rain and the wind. Units come from the answer itself (current_units and
    daily_units). A value that is missing (None) is shown as 'not available'."""
    current = data.get('current', {})
    daily = data.get('daily', {})
    current_units = data.get('current_units', {})
    daily_units = data.get('daily_units', {})

    def format_value(value, unit=''):
        if value is None:
            return 'not available'
        if unit == '%':
            return f'{value}%'
        return f'{value} {unit}'.strip()

    def daily_value(key):
        values = daily.get(key) or []
        return values[0] if values else None

    code = current.get('weather_code')
    condition = describe(code) if code is not None else 'not available'

    temperature = format_value(
        current.get('temperature_2m'),
        current_units.get('temperature_2m', '')
    )

    humidity = format_value(
        current.get('relative_humidity_2m'),
        current_units.get('relative_humidity_2m', '')
    )

    wind = format_value(
        current.get('wind_speed_10m'),
        current_units.get('wind_speed_10m', '')
    )

    low = format_value(
        daily_value('temperature_2m_min'),
        daily_units.get('temperature_2m_min', '')
    )

    high = format_value(
        daily_value('temperature_2m_max'),
        daily_units.get('temperature_2m_max', '')
    )

    rain = format_value(
        daily_value('precipitation_probability_max'),
        daily_units.get('precipitation_probability_max', '')
    )

    max_wind = format_value(
        daily_value('wind_speed_10m_max'),
        daily_units.get('wind_speed_10m_max', '')
    )

    return '\n'.join([
        f'Weather Report: {place.label()}',
        f'Current weather: {condition}',
        f'Temperature: {temperature}',
        f'Humidity: {humidity}',
        f'Wind speed: {wind}',
        f"Today's low: {low}",
        f"Today's high: {high}",
        f'Chance of rain: {rain}',
        f'Maximum wind speed: {max_wind}',
        'Weather data by Open-Meteo.com (https://open-meteo.com/)'
    ])


# ------------------------------------------------------------------------------ TODO 5: all together
def weather_for(name: str, get=requests.get) -> str:
    """Find the place, get its forecast and return the report. A WeatherError from any step is not
    caught here: it goes up to main(), which prints it."""
    place = find_place(name, get)
    data = get_forecast(place, get)
    return make_report(place, data)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Today's weather for a city, from Open-Meteo.")
    parser.add_argument('city', nargs='*', help='the city, such as Pune or "Leh, India"')
    parser.add_argument('--saved', metavar='FOLDER', help='answer from saved files instead of the internet')
    args = parser.parse_args(argv)
    try:
        name = ' '.join(args.city) or input('City: ')
        get = saved_answers(args.saved) if args.saved else requests.get
        print(weather_for(name, get))
    except WeatherError as err:
        print(f'Sorry: {err}')
        return 1
    except (EOFError, KeyboardInterrupt):
        print()
        return 1
    return 0


if __name__ == '__main__':
    sys.exit(main())







# Weather Report from a Public API

A Python command-line application that fetches real-time weather information for cities using the Open-Meteo API.

Developed as part of the Workora Python Development Internship.

## Features

- Real-time weather information
- City search using the Geocoding API
- Current temperature and weather conditions
- Humidity and wind speed
- Daily minimum and maximum temperatures
- Chance of rain
- Offline mode using saved API responses
- Friendly error handling
- No API key required

## Technologies Used

- Python
- Requests library
- Open-Meteo API
- JSON
- Git and GitHub

## Installation

Create a virtual environment:

```bash
python -m venv .venv
```

Activate the virtual environment on Windows:

```powershell
.\.venv\Scripts\Activate.ps1
```

Install the dependency:

```bash
pip install requests
```

## Usage

Get live weather information:

```bash
python weather.py Pune
```

Search for a city with its country:

```bash
python weather.py "Leh, India"
```

Use offline mode:

```bash
python weather.py Pune --saved data/saved
```

## Sample Output

Example using saved weather data:

```text
Weather Report: Pune, Maharashtra, India
Current weather: mainly clear
Temperature: 24.6 °C
Humidity: 52%
Wind speed: 5.4 km/h
Today's low: 17.8 °C
Today's high: 30.9 °C
Chance of rain: 5%
Maximum wind speed: 11.2 km/h
```

## Testing

Run the automated checker:

```bash
python check.py
```

Result: **15 of 15 checks passed.**

## Screenshots

### Automated Tests

![Tests Passed](screenshots/tests-passed.png)

### Live Weather Report

![Live Weather](screenshots/live-weather.png)

### Offline Weather Report

![Offline Weather](screenshots/offline-weather.png)

### Error Handling

![Error Handling](screenshots/error-handling.png)

## API Attribution

Weather data by [Open-Meteo.com](https://open-meteo.com/).

## Author

Saurabh

GitHub: [koliv1264-alt](https://github.com/koliv1264-alt)

## Internship

Workora - Python Development Internship

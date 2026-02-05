import httpx
from app.config import settings

class WeatherService:
    BASE_URL = "https://api.openweathermap.org/data/2.5"
    
    def __init__(self):
        self.api_key = settings.OPENWEATHERMAP_API_KEY
    
    async def get_current_weather(self, city: str):
        """Fetch current weather from OpenWeatherMap API"""
        if not self.api_key or self.api_key == "your_api_key_here":
            # Return mock data if no API key
            return self._get_mock_current_weather(city)
        
        try:
            async with httpx.AsyncClient() as client:
                response = await client.get(
                    f"{self.BASE_URL}/weather",
                    params={
                        "q": city,
                        "appid": self.api_key,
                        "units": "metric"
                    }
                )
                data = response.json()
                # If API returns error (401, 404, etc.), use mock data
                if data.get("cod") != 200:
                    return self._get_mock_current_weather(city)
                return data
        except Exception:
            return self._get_mock_current_weather(city)
    
    async def get_forecast(self, city: str, days: int = 5):
        """Fetch weather forecast from OpenWeatherMap API"""
        if not self.api_key or self.api_key == "your_api_key_here":
            # Return mock data if no API key
            return self._get_mock_forecast(city, days)
        
        try:
            async with httpx.AsyncClient() as client:
                response = await client.get(
                    f"{self.BASE_URL}/forecast",
                    params={
                        "q": city,
                        "appid": self.api_key,
                        "units": "metric",
                        "cnt": days * 8  # 8 forecasts per day (3-hour intervals)
                    }
                )
                data = response.json()
                # If API returns error, use mock data
                if data.get("cod") != "200":
                    return self._get_mock_forecast(city, days)
                return data
        except Exception:
            return self._get_mock_forecast(city, days)
    
    def _get_mock_current_weather(self, city: str):
        """Return mock weather data for testing without API key"""
        import random
        return {
            "cod": 200,
            "name": city.title(),
            "sys": {"country": "AU"},
            "coord": {"lat": -33.87, "lon": 151.21},
            "main": {
                "temp": round(random.uniform(15, 30), 1),
                "feels_like": round(random.uniform(14, 32), 1),
                "temp_min": round(random.uniform(12, 20), 1),
                "temp_max": round(random.uniform(25, 35), 1),
                "humidity": random.randint(40, 80),
                "pressure": random.randint(1010, 1025)
            },
            "wind": {
                "speed": round(random.uniform(2, 15), 1),
                "deg": random.randint(0, 360)
            },
            "weather": [{
                "main": random.choice(["Clear", "Clouds", "Rain", "Sunny"]),
                "description": "mock weather data - add API key for real data",
                "icon": "01d"
            }],
            "visibility": 10000,
            "clouds": {"all": random.randint(0, 100)}
        }
    
    def _get_mock_forecast(self, city: str, days: int):
        """Return mock forecast data for testing without API key"""
        import random
        from datetime import datetime, timedelta
        
        forecasts = []
        base_time = datetime.utcnow()
        
        for i in range(days * 8):
            forecast_time = base_time + timedelta(hours=i * 3)
            forecasts.append({
                "dt_txt": forecast_time.strftime("%Y-%m-%d %H:%M:%S"),
                "main": {
                    "temp": round(random.uniform(15, 30), 1),
                    "feels_like": round(random.uniform(14, 32), 1),
                    "temp_min": round(random.uniform(12, 20), 1),
                    "temp_max": round(random.uniform(25, 35), 1),
                    "humidity": random.randint(40, 80),
                    "pressure": random.randint(1010, 1025)
                },
                "weather": [{
                    "main": random.choice(["Clear", "Clouds", "Rain"]),
                    "description": "mock forecast data",
                    "icon": "01d"
                }],
                "wind": {
                    "speed": round(random.uniform(2, 15), 1),
                    "deg": random.randint(0, 360)
                },
                "clouds": {"all": random.randint(0, 100)},
                "pop": random.random()
            })
        
        return {
            "cod": "200",
            "city": {
                "name": city.title(),
                "country": "AU",
                "coord": {"lat": -33.87, "lon": 151.21}
            },
            "list": forecasts
        }

weather_service = WeatherService()

from pydantic import BaseModel
from typing import Optional
from datetime import datetime

class WeatherData(BaseModel):
    city: str
    country: str
    temperature: float
    feels_like: float
    humidity: int
    pressure: int
    wind_speed: float
    wind_direction: int
    description: str
    icon: str
    timestamp: datetime

class ForecastData(BaseModel):
    city: str
    country: str
    forecasts: list
    
class HistoricalData(BaseModel):
    city: str
    start_date: datetime
    end_date: datetime
    data: list

class PredictionData(BaseModel):
    city: str
    predicted_temperature: float
    predicted_humidity: int
    confidence: float
    prediction_date: datetime

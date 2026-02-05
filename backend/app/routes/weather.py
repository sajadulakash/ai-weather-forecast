from fastapi import APIRouter, HTTPException, Query
from typing import Optional, List
from datetime import datetime
from app.services.weather_service import weather_service
from app.database import get_db, save_weather_data, get_historical_data

router = APIRouter(prefix="/api/weather", tags=["Weather"])

# Popular world cities for autocomplete suggestions
WORLD_CITIES = [
    "Abu Dhabi", "Abuja", "Accra", "Addis Ababa", "Adelaide", "Ahmedabad", "Algiers", "Almaty", "Amman", "Amsterdam",
    "Ankara", "Antananarivo", "Apia", "Ashgabat", "Asmara", "Astana", "Asuncion", "Athens", "Auckland", "Baghdad",
    "Baku", "Bamako", "Bangkok", "Bangui", "Banjul", "Barcelona", "Beijing", "Beirut", "Belgrade", "Belmopan",
    "Berlin", "Bern", "Bishkek", "Bissau", "Bogota", "Brasilia", "Bratislava", "Brazzaville", "Bridgetown", "Brussels",
    "Bucharest", "Budapest", "Buenos Aires", "Cairo", "Canberra", "Cape Town", "Caracas", "Cardiff", "Casablanca", "Chennai",
    "Chicago", "Chisinau", "Colombo", "Conakry", "Copenhagen", "Dakar", "Damascus", "Dar es Salaam", "Delhi", "Dhaka",
    "Dili", "Djibouti", "Dodoma", "Doha", "Dubai", "Dublin", "Dushanbe", "Edinburgh", "Freetown", "Gaborone",
    "Geneva", "Georgetown", "Gitega", "Guatemala City", "Hanoi", "Harare", "Havana", "Helsinki", "Ho Chi Minh City", "Hong Kong",
    "Honiara", "Houston", "Islamabad", "Istanbul", "Jakarta", "Jerusalem", "Johannesburg", "Juba", "Kabul", "Kampala",
    "Kathmandu", "Khartoum", "Kiev", "Kigali", "Kingston", "Kinshasa", "Kuala Lumpur", "Kuwait City", "La Paz", "Lagos",
    "Libreville", "Lilongwe", "Lima", "Lisbon", "Ljubljana", "Lome", "London", "Los Angeles", "Luanda", "Lusaka",
    "Luxembourg", "Madrid", "Majuro", "Malabo", "Male", "Managua", "Manama", "Manila", "Maputo", "Maseru",
    "Mbabane", "Mecca", "Medina", "Melbourne", "Mexico City", "Miami", "Minsk", "Mogadishu", "Monaco", "Monrovia",
    "Montevideo", "Montreal", "Moroni", "Moscow", "Mumbai", "Muscat", "Nairobi", "Nassau", "Nay Pyi Taw", "New Delhi",
    "New York", "Niamey", "Nicosia", "Nouakchott", "Noumea", "Nuku'alofa", "Nur-Sultan", "Oslo", "Ottawa", "Ouagadougou",
    "Pago Pago", "Palikir", "Panama City", "Paramaribo", "Paris", "Perth", "Phnom Penh", "Podgorica", "Port Louis", "Port Moresby",
    "Port Vila", "Port-au-Prince", "Porto-Novo", "Prague", "Praia", "Pretoria", "Pyongyang", "Quito", "Rabat", "Reykjavik",
    "Riga", "Riyadh", "Rome", "Roseau", "Saint George's", "San Francisco", "San Jose", "San Juan", "San Marino", "San Salvador",
    "Sanaa", "Santiago", "Santo Domingo", "Sao Paulo", "Sao Tome", "Sarajevo", "Seattle", "Seoul", "Shanghai", "Singapore",
    "Skopje", "Sofia", "St. John's", "Stockholm", "Suva", "Sydney", "Taipei", "Tallinn", "Tarawa", "Tashkent",
    "Tbilisi", "Tegucigalpa", "Tehran", "Tel Aviv", "Thimphu", "Tirana", "Tokyo", "Toronto", "Tripoli", "Tunis",
    "Ulaanbaatar", "Vaduz", "Valletta", "Vancouver", "Vatican City", "Victoria", "Vienna", "Vientiane", "Vilnius", "Warsaw",
    "Washington", "Wellington", "Windhoek", "Yamoussoukro", "Yaounde", "Yerevan", "Zagreb", "Zurich"
]

@router.get("/suggestions")
async def get_city_suggestions(q: str = Query(..., min_length=1, description="Search query")):
    """Get city name suggestions for autocomplete"""
    query = q.lower().strip()
    
    # Find matching cities (starts with or contains the query)
    suggestions = []
    
    # First, add cities that start with the query
    for city in WORLD_CITIES:
        if city.lower().startswith(query):
            suggestions.append(city)
    
    # Then, add cities that contain the query (but don't start with it)
    for city in WORLD_CITIES:
        if query in city.lower() and city not in suggestions:
            suggestions.append(city)
    
    # Limit to 10 suggestions
    return {"suggestions": suggestions[:10], "query": q}

@router.get("/current/{city}")
async def get_current_weather(city: str):
    """Get current weather for a city"""
    try:
        data = await weather_service.get_current_weather(city)
        
        if data.get("cod") != 200:
            raise HTTPException(status_code=404, detail=f"City '{city}' not found")
        
        # Parse and format response
        weather_data = {
            "city": data["name"],
            "country": data["sys"]["country"],
            "coordinates": {
                "lat": data["coord"]["lat"],
                "lon": data["coord"]["lon"]
            },
            "temperature": {
                "current": data["main"]["temp"],
                "feels_like": data["main"]["feels_like"],
                "min": data["main"]["temp_min"],
                "max": data["main"]["temp_max"]
            },
            "humidity": data["main"]["humidity"],
            "pressure": data["main"]["pressure"],
            "wind": {
                "speed": data["wind"]["speed"],
                "direction": data["wind"].get("deg", 0)
            },
            "weather": {
                "main": data["weather"][0]["main"],
                "description": data["weather"][0]["description"],
                "icon": data["weather"][0]["icon"]
            },
            "visibility": data.get("visibility", 0),
            "clouds": data["clouds"]["all"],
            "timestamp": datetime.utcnow().isoformat()
        }
        
        # Save to database for historical tracking
        save_weather_data(city, weather_data)
        
        return weather_data
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/forecast/{city}")
async def get_weather_forecast(city: str, days: Optional[int] = Query(5, ge=1, le=5)):
    """Get weather forecast for a city (up to 5 days)"""
    try:
        data = await weather_service.get_forecast(city, days)
        
        if data.get("cod") != "200":
            raise HTTPException(status_code=404, detail=f"City '{city}' not found")
        
        # Group forecasts by day for daily summary
        from collections import defaultdict
        daily_data = defaultdict(list)
        
        for item in data["list"]:
            date_str = item["dt_txt"].split(" ")[0]  # Get just the date part
            daily_data[date_str].append(item)
        
        # Create daily summaries
        daily_forecasts = []
        for date_str, items in sorted(daily_data.items())[:days]:
            # Calculate daily aggregates
            temps = [item["main"]["temp"] for item in items]
            humidities = [item["main"]["humidity"] for item in items]
            pressures = [item["main"]["pressure"] for item in items]
            pops = [item.get("pop", 0) for item in items]
            
            # Get most common weather condition
            weather_conditions = [item["weather"][0]["main"] for item in items]
            most_common_weather = max(set(weather_conditions), key=weather_conditions.count)
            weather_descriptions = [item["weather"][0]["description"] for item in items]
            most_common_desc = max(set(weather_descriptions), key=weather_descriptions.count)
            
            # Get midday icon (12:00) or first available
            midday_item = next((item for item in items if "12:00:00" in item["dt_txt"]), items[len(items)//2])
            
            daily_forecasts.append({
                "date": date_str,
                "day_name": datetime.strptime(date_str, "%Y-%m-%d").strftime("%A"),
                "temperature": {
                    "avg": round(sum(temps) / len(temps), 1),
                    "min": round(min(temps), 1),
                    "max": round(max(temps), 1)
                },
                "humidity": round(sum(humidities) / len(humidities)),
                "pressure": round(sum(pressures) / len(pressures)),
                "weather": {
                    "main": most_common_weather,
                    "description": most_common_desc,
                    "icon": midday_item["weather"][0]["icon"]
                },
                "wind": {
                    "speed": round(sum(item["wind"]["speed"] for item in items) / len(items), 1),
                    "direction": items[len(items)//2]["wind"].get("deg", 0)
                },
                "pop": round(max(pops) * 100),  # Max probability of precipitation for the day
                "hourly": [
                    {
                        "time": item["dt_txt"].split(" ")[1][:5],
                        "temp": round(item["main"]["temp"], 1),
                        "weather": item["weather"][0]["main"],
                        "icon": item["weather"][0]["icon"]
                    }
                    for item in items
                ]
            })
        
        return {
            "city": data["city"]["name"],
            "country": data["city"]["country"],
            "coordinates": {
                "lat": data["city"]["coord"]["lat"],
                "lon": data["city"]["coord"]["lon"]
            },
            "forecast_days": len(daily_forecasts),
            "forecasts": daily_forecasts
        }
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/historical/{city}")
async def get_historical_weather(
    city: str, 
    start_date: str = Query(..., description="Start date (YYYY-MM-DD)"),
    end_date: str = Query(..., description="End date (YYYY-MM-DD)")
):
    """Get historical weather data for a city from our database"""
    try:
        # Validate dates
        start = datetime.strptime(start_date, "%Y-%m-%d")
        end = datetime.strptime(end_date, "%Y-%m-%d")
        
        if start > end:
            raise HTTPException(status_code=400, detail="Start date must be before end date")
        
        # Get from database
        historical_data = get_historical_data(city, start, end)
        
        return {
            "city": city,
            "start_date": start_date,
            "end_date": end_date,
            "record_count": len(historical_data),
            "data": historical_data
        }
        
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid date format. Use YYYY-MM-DD")
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

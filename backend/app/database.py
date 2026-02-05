from sqlalchemy import create_engine, Column, Integer, String, Float, DateTime, Text
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from datetime import datetime
import json
from app.config import settings

# Database setup - MySQL configuration
# Remove check_same_thread for MySQL (it's SQLite-specific)
if settings.DATABASE_URL.startswith("sqlite"):
    engine = create_engine(settings.DATABASE_URL, connect_args={"check_same_thread": False})
else:
    # MySQL/PostgreSQL - with connection pool settings
    engine = create_engine(
        settings.DATABASE_URL,
        pool_pre_ping=True,
        pool_recycle=3600,
        echo=settings.DEBUG
    )

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

# Database Models
class City(Base):
    __tablename__ = "cities"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), index=True)
    country = Column(String(100))
    latitude = Column(Float)
    longitude = Column(Float)
    created_at = Column(DateTime, default=datetime.utcnow)

class WeatherRecord(Base):
    __tablename__ = "weather_records"
    
    id = Column(Integer, primary_key=True, index=True)
    city_name = Column(String(100), index=True)
    temperature = Column(Float)
    feels_like = Column(Float)
    humidity = Column(Integer)
    pressure = Column(Integer)
    wind_speed = Column(Float)
    wind_direction = Column(Integer)
    weather_main = Column(String(100))
    weather_description = Column(String(255))
    raw_data = Column(Text)  # Store full JSON
    recorded_at = Column(DateTime, default=datetime.utcnow, index=True)

class Prediction(Base):
    __tablename__ = "predictions"
    
    id = Column(Integer, primary_key=True, index=True)
    city_name = Column(String(100), index=True)
    predicted_temp = Column(Float)
    predicted_humidity = Column(Integer)
    confidence = Column(Float)
    prediction_for = Column(DateTime)
    created_at = Column(DateTime, default=datetime.utcnow)

class SearchHistory(Base):
    __tablename__ = "search_history"
    
    id = Column(Integer, primary_key=True, index=True)
    city_name = Column(String(100))
    search_type = Column(String(50))
    created_at = Column(DateTime, default=datetime.utcnow)

# Initialize database
def init_db():
    Base.metadata.create_all(bind=engine)
    print("Database initialized successfully!")

# Database dependency
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# Helper functions
def save_weather_data(city: str, weather_data: dict):
    """Save weather data to database"""
    db = SessionLocal()
    try:
        record = WeatherRecord(
            city_name=city.lower(),
            temperature=weather_data["temperature"]["current"],
            feels_like=weather_data["temperature"]["feels_like"],
            humidity=weather_data["humidity"],
            pressure=weather_data["pressure"],
            wind_speed=weather_data["wind"]["speed"],
            wind_direction=weather_data["wind"]["direction"],
            weather_main=weather_data["weather"]["main"],
            weather_description=weather_data["weather"]["description"],
            raw_data=json.dumps(weather_data),
            recorded_at=datetime.utcnow()
        )
        db.add(record)
        db.commit()
    except Exception as e:
        db.rollback()
        print(f"Error saving weather data: {e}")
    finally:
        db.close()

def get_historical_data(city: str, start_date: datetime, end_date: datetime):
    """Get historical weather data from database"""
    db = SessionLocal()
    try:
        records = db.query(WeatherRecord).filter(
            WeatherRecord.city_name == city.lower(),
            WeatherRecord.recorded_at >= start_date,
            WeatherRecord.recorded_at <= end_date
        ).order_by(WeatherRecord.recorded_at.desc()).all()
        
        return [
            {
                "temperature": r.temperature,
                "feels_like": r.feels_like,
                "humidity": r.humidity,
                "pressure": r.pressure,
                "wind_speed": r.wind_speed,
                "weather": r.weather_main,
                "description": r.weather_description,
                "recorded_at": r.recorded_at.isoformat()
            }
            for r in records
        ]
    finally:
        db.close()

def get_all_weather_records():
    """Get all weather records for ML training"""
    db = SessionLocal()
    try:
        records = db.query(WeatherRecord).all()
        return records
    finally:
        db.close()

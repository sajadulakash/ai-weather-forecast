from fastapi import APIRouter, HTTPException, Query
from typing import Optional
from datetime import datetime, timedelta
import numpy as np
import pandas as pd
from app.services.weather_service import weather_service
from app.services.prediction_service import prediction_service

router = APIRouter(prefix="/api/prediction", tags=["AI Prediction"])

@router.get("/models")
async def get_available_models():
    """Get list of available prediction models"""
    try:
        models = prediction_service.get_available_models()
        return {
            "models": models,
            "default": "historical"
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/models/compare")
async def compare_models():
    """Compare performance of available models"""
    try:
        comparison = prediction_service.compare_models()
        return {
            "comparison": comparison,
            "recommendation": "historical" if comparison["historical"].get("r2_score", 0) > comparison["realtime"].get("r2_score", 0) else "realtime"
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/{city}")
async def get_ai_prediction(
    city: str, 
    days: Optional[int] = Query(7, ge=1, le=14),
    model: Optional[str] = Query("historical", description="Model type: 'historical' or 'realtime'")
):
    """Get AI-based weather prediction for a city using selected model"""
    try:
        # Validate model type
        if model not in ["historical", "realtime"]:
            model = "historical"
        
        # First get current weather to use as base
        current_data = await weather_service.get_current_weather(city)
        
        if current_data.get("cod") != 200:
            raise HTTPException(status_code=404, detail=f"City '{city}' not found")
        
        # Generate predictions using selected model
        result = prediction_service.predict_weather(
            city=city,
            current_temp=current_data["main"]["temp"],
            current_humidity=current_data["main"]["humidity"],
            current_pressure=current_data["main"]["pressure"],
            current_wind=current_data["wind"]["speed"],
            days=days,
            model_type=model
        )
        
        return {
            "city": current_data["name"],
            "country": current_data["sys"]["country"],
            "model_info": result["model_info"],
            "prediction_generated_at": datetime.utcnow().isoformat(),
            "prediction_days": days,
            "predictions": result["predictions"],
            "disclaimer": "AI predictions are estimates based on historical patterns and current conditions."
        }
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/accuracy/metrics")
async def get_prediction_accuracy(model: Optional[str] = Query("historical")):
    """Get AI model accuracy metrics for specified model"""
    try:
        metrics = prediction_service.get_model_metrics(model)
        return {
            "model_type": model,
            "metrics": metrics
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

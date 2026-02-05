from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.routes import weather, prediction
from app.database import init_db

app = FastAPI(
    title="AI Weather Forecast API",
    description="An AI-Enabled Weather Forecast Web Platform with Real-Time and Historical Analysis",
    version="1.0.0"
)

# CORS middleware for frontend integration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(weather.router)
app.include_router(prediction.router)

# Initialize database on startup
@app.on_event("startup")
async def startup_event():
    init_db()

@app.get("/")
async def root():
    return {
        "message": "Welcome to AI Weather Forecast API",
        "docs": "/docs",
        "endpoints": {
            "current_weather": "/api/weather/current/{city}",
            "forecast": "/api/weather/forecast/{city}",
            "historical": "/api/weather/historical/{city}",
            "ai_prediction": "/api/prediction/{city}"
        }
    }

@app.get("/health")
async def health_check():
    return {"status": "healthy"}

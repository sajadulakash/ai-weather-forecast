# AI-Enabled Weather Forecast Web Platform

An AI-Enabled Weather Forecast Web Platform with Real-Time and Historical Analysis.

## Project Structure

```
Project/
├── backend/                 # Python FastAPI Backend
│   ├── app/
│   │   ├── main.py         # FastAPI application entry point
│   │   ├── config.py       # Configuration settings
│   │   ├── routes/         # API endpoints
│   │   ├── models/         # Pydantic models
│   │   └── services/       # Business logic services
│   ├── requirements.txt    # Python dependencies
│   └── .env.example        # Environment variables template
│
├── frontend/               # Next.js React Frontend
│   ├── src/
│   │   └── app/           # Next.js app router pages
│   ├── package.json       # Node.js dependencies
│   └── tailwind.config.js # Tailwind CSS configuration
│
├── ml_models/             # Machine Learning Models
│   └── weather_predictor.py # Weather prediction model
│
├── database/              # Database Files
│   └── schema.sql         # Database schema
│
└── docs/                  # Documentation
    └── README.md          # This file
```

## Features

- 🌡️ **Real-Time Weather**: Current weather conditions for any city
- 📊 **Historical Analysis**: Past weather data analysis and trends
- 🤖 **AI Predictions**: Machine learning powered weather forecasts
- 📱 **Responsive UI**: Modern, mobile-friendly web interface

## Tech Stack

### Backend
- Python 3.10+
- FastAPI
- SQLAlchemy
- httpx (async HTTP client)

### Frontend
- Next.js 14
- React 18
- Tailwind CSS
- Chart.js

### AI/ML
- Scikit-learn
- Prophet
- Pandas/NumPy

### Database
- SQLite (development)
- PostgreSQL (production)

## Getting Started

### Prerequisites
- Python 3.10+
- Node.js 18+
- npm or yarn

### Backend Setup

1. Navigate to backend directory:
   ```bash
   cd Project/backend
   ```

2. Create virtual environment:
   ```bash
   python -m venv venv
   source venv/bin/activate  # Linux/Mac
   ```

3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

4. Copy environment file and add your API key:
   ```bash
   cp .env.example .env
   # Edit .env and add your OpenWeatherMap API key
   ```

5. Run the server:
   ```bash
   uvicorn app.main:app --reload
   ```

### Frontend Setup

1. Navigate to frontend directory:
   ```bash
   cd Project/frontend
   ```

2. Install dependencies:
   ```bash
   npm install
   ```

3. Run development server:
   ```bash
   npm run dev
   ```

## API Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/api/weather/current/{city}` | GET | Get current weather |
| `/api/weather/forecast/{city}` | GET | Get weather forecast |
| `/api/weather/historical/{city}` | GET | Get historical data |
| `/api/prediction/{city}` | GET | Get AI predictions |

## License

This project is for educational purposes as part of ICT654 Capstone Project.

# 🌤️ AI-Enabled Weather Forecast Web Platform

A full-stack weather forecasting application with real-time weather data and AI-powered predictions using Machine Learning.

![Python](https://img.shields.io/badge/Python-3.10-blue)
![FastAPI](https://img.shields.io/badge/FastAPI-0.109.0-green)
![Next.js](https://img.shields.io/badge/Next.js-14-black)
![MySQL](https://img.shields.io/badge/MySQL-8.0-orange)
![scikit-learn](https://img.shields.io/badge/scikit--learn-1.4.0-yellow)

## 📋 Table of Contents

- [Features](#-features)
- [Tech Stack](#-tech-stack)
- [Project Structure](#-project-structure)
- [Prerequisites](#-prerequisites)
- [Installation](#-installation)
- [Running the Project](#-running-the-project)
- [API Endpoints](#-api-endpoints)
- [ML Models](#-ml-models)
- [Screenshots](#-screenshots)

---

## ✨ Features

- 🌡️ **Real-Time Weather** - Current weather data from OpenWeatherMap API
- 📅 **5-Day Forecast** - Daily weather forecasts with detailed metrics
- 🤖 **AI Predictions** - 7-day ML-powered weather predictions
- 🧠 **Dual ML Models** - Choose between Historical and Real-Time models
- 📊 **Interactive Charts** - Temperature, humidity, and precipitation visualizations
- 🔍 **City Autocomplete** - Smart city search suggestions
- 🌙 **Dark Theme** - Modern dark night UI design
- 💾 **MySQL Database** - Persistent weather data storage

---

## 🛠️ Tech Stack

### Backend
| Technology | Version | Purpose |
|------------|---------|---------|
| Python | 3.10 | Runtime |
| FastAPI | 0.109.0 | REST API Framework |
| Uvicorn | 0.27.0 | ASGI Server |
| SQLAlchemy | 2.0.25 | ORM |
| PyMySQL | 1.1.1 | MySQL Connector |

### Frontend
| Technology | Version | Purpose |
|------------|---------|---------|
| Next.js | 14 | React Framework |
| React | 18 | UI Library |
| Tailwind CSS | 3.4 | Styling |
| Chart.js | 4.4 | Data Visualization |

### Machine Learning
| Technology | Version | Purpose |
|------------|---------|---------|
| scikit-learn | 1.4.0 | ML Library |
| pandas | 2.1.4 | Data Processing |
| numpy | 1.26.3 | Numerical Computing |

### Database
| Technology | Version | Purpose |
|------------|---------|---------|
| MySQL | 8.0 | Database Server |

---

## 📁 Project Structure

```
Project/
├── backend/                    # FastAPI Backend
│   ├── app/
│   │   ├── main.py            # FastAPI application entry
│   │   ├── database.py        # SQLAlchemy ORM models
│   │   ├── routes/
│   │   │   ├── weather.py     # Weather API endpoints
│   │   │   └── prediction.py  # AI prediction endpoints
│   │   └── services/
│   │       ├── weather_service.py    # OpenWeatherMap integration
│   │       └── prediction_service.py # ML prediction logic
│   ├── .env                   # Environment variables
│   └── requirements.txt       # Python dependencies
│
├── frontend/                   # Next.js Frontend
│   ├── src/app/
│   │   ├── page.tsx           # Main UI component
│   │   └── components/
│   │       └── Charts.tsx     # Chart components
│   ├── package.json           # Node dependencies
│   └── tailwind.config.ts     # Tailwind configuration
│
├── ml_models/                  # Machine Learning
│   ├── train_model.py         # Train from MySQL (Real-Time)
│   ├── train_from_kaggle.py   # Train from CSV (Historical)
│   ├── historical_model.pkl   # Historical model (122K samples)
│   ├── realtime_model.pkl     # Real-Time model (5K samples)
│   └── datasets/              # Training datasets
│
├── database/                   # Database scripts
│   └── schema.sql             # MySQL schema
│
├── environment.yml            # Conda environment
└── README.md                  # This file
```

---

## 📦 Prerequisites

Before starting, ensure you have:

1. **Miniconda/Anaconda** - [Download](https://docs.conda.io/en/latest/miniconda.html)
2. **Node.js 18+** - [Download](https://nodejs.org/)
3. **MySQL 8.0** - [Download](https://dev.mysql.com/downloads/)
4. **Git** - [Download](https://git-scm.com/)

---

## 🚀 Installation

### Step 1: Clone the Repository

```bash
cd ~/Desktop
git clone <repository-url> "New Folder"
cd "New Folder/Project"
```

### Step 2: Create Conda Environment

```bash
# Create environment from yml file
conda env create -f environment.yml

# Activate environment
conda activate project

# Verify installation
python --version  # Should show Python 3.10.x
```

### Step 3: Setup MySQL Database

```bash
# Login to MySQL (use your MySQL root password)
sudo mysql -u root -p

# Run these SQL commands:
CREATE DATABASE weather_forecast_db;
USE weather_forecast_db;

# Create tables
CREATE TABLE cities (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    country VARCHAR(10),
    latitude DECIMAL(10, 6),
    longitude DECIMAL(10, 6),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE weather_records (
    id INT AUTO_INCREMENT PRIMARY KEY,
    city_id INT,
    city_name VARCHAR(100),
    temperature DECIMAL(5, 2),
    feels_like DECIMAL(5, 2),
    humidity INT,
    pressure INT,
    wind_speed DECIMAL(5, 2),
    wind_direction INT,
    weather_main VARCHAR(50),
    weather_description VARCHAR(100),
    recorded_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (city_id) REFERENCES cities(id)
);

CREATE TABLE predictions (
    id INT AUTO_INCREMENT PRIMARY KEY,
    city_id INT,
    prediction_date DATE,
    predicted_temp DECIMAL(5, 2),
    predicted_humidity INT,
    confidence DECIMAL(5, 2),
    model_version VARCHAR(50),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (city_id) REFERENCES cities(id)
);

CREATE TABLE search_history (
    id INT AUTO_INCREMENT PRIMARY KEY,
    city_name VARCHAR(100),
    searched_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

EXIT;
```

### Step 4: Configure Backend Environment

```bash
cd backend

# Create .env file
cat > .env << EOF
# OpenWeatherMap API Key (Get from: https://openweathermap.org/api)
OPENWEATHERMAP_API_KEY=your_api_key_here

# MySQL Database Configuration
DB_HOST=localhost
DB_PORT=3306
DB_USER=root
DB_PASSWORD=your_mysql_password
DB_NAME=weather_forecast_db
DATABASE_URL=mysql+pymysql://root:your_mysql_password@localhost:3306/weather_forecast_db
EOF
```

> ⚠️ **Important**: Replace `your_api_key_here` with your OpenWeatherMap API key and `your_mysql_password` with your MySQL password.

### Step 5: Install Frontend Dependencies

```bash
cd ../frontend

# Install Node packages
npm install
```

### Step 6: Train ML Models (Optional)

The trained models are already included. To retrain:

```bash
cd ../ml_models

# Train Historical Model (from Kaggle dataset)
python train_from_kaggle.py

# Train Real-Time Model (from MySQL + synthetic data)
python train_model.py
```

---

## ▶️ Running the Project

### Terminal 1: Start Backend Server

```bash
# Navigate to backend
cd ~/Desktop/"New Folder"/Project/backend

# Activate conda environment
conda activate project

# Start FastAPI server
uvicorn app.main:app --reload --host 0.0.0.0 --port 5757
```

Backend will be running at: **http://localhost:5757**

### Terminal 2: Start Frontend Server

```bash
# Navigate to frontend
cd ~/Desktop/"New Folder"/Project/frontend

# Start Next.js development server
npm run dev
```

Frontend will be running at: **http://localhost:3737**

### Access the Application

Open your browser and go to: **http://localhost:3737**

---

## 📡 API Endpoints

### Weather Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/weather/current/{city}` | Get current weather |
| GET | `/api/weather/forecast/{city}?days=5` | Get 5-day forecast |
| GET | `/api/weather/suggestions?q={query}` | City autocomplete |

### AI Prediction Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/prediction/{city}?days=7&model=historical` | Get AI predictions |
| GET | `/api/prediction/models` | List available models |
| GET | `/api/prediction/models/compare` | Compare model performance |

### Example API Calls

```bash
# Get current weather for Sydney
curl http://localhost:5757/api/weather/current/Sydney

# Get 5-day forecast
curl http://localhost:5757/api/weather/forecast/London?days=5

# Get AI prediction using historical model
curl "http://localhost:5757/api/prediction/Tokyo?days=7&model=historical"

# Get AI prediction using real-time model
curl "http://localhost:5757/api/prediction/Tokyo?days=7&model=realtime"

# List available models
curl http://localhost:5757/api/prediction/models
```

---

## 🧠 ML Models

### Historical Model (📚)

| Property | Value |
|----------|-------|
| Algorithm | Random Forest Regressor |
| Trees | 200 |
| Training Samples | 122,381 |
| Data Source | Global Weather Repository (190+ countries) |
| Accuracy (R²) | 96.64% |
| MAE | ±1.21°C |

### Real-Time Model (🔄)

| Property | Value |
|----------|-------|
| Algorithm | Random Forest Regressor |
| Trees | 200 |
| Training Samples | 5,012 |
| Data Source | MySQL Database + Synthetic Data |
| Accuracy (R²) | 94.61% |
| MAE | ±1.79°C |

---

## 🎨 Screenshots

### Current Weather
- Real-time temperature, humidity, pressure, wind
- Weather condition with icons
- Feels-like temperature

### 5-Day Forecast
- Daily weather predictions
- High/Low temperatures
- Precipitation probability

### AI Prediction Tab
- Model selection (Historical vs Real-Time)
- 7-day AI predictions
- Confidence scores
- Model performance metrics

### Charts & Analysis
- Temperature trends
- Humidity charts
- Precipitation probability
- Weather distribution

---

## 🔧 Troubleshooting

### Backend won't start
```bash
# Check if port is in use
lsof -i:5757

# Kill existing process
pkill -f uvicorn
```

### MySQL connection error
```bash
# Verify MySQL is running
sudo systemctl status mysql

# Test connection
mysql -u root -p -e "SHOW DATABASES;"
```

### Frontend compilation error
```bash
# Clear cache and reinstall
cd frontend
rm -rf node_modules .next
npm install
npm run dev
```

### Model not loading
```bash
# Check if model files exist
ls -la ml_models/*.pkl

# Retrain if missing
cd ml_models
python train_from_kaggle.py
python train_model.py
```

---

## 📝 Environment Variables

| Variable | Description | Example |
|----------|-------------|---------|
| `OPENWEATHERMAP_API_KEY` | API key for weather data | `abc123...` |
| `DB_HOST` | MySQL host | `localhost` |
| `DB_PORT` | MySQL port | `3306` |
| `DB_USER` | MySQL username | `root` |
| `DB_PASSWORD` | MySQL password | `your_password` |
| `DB_NAME` | Database name | `weather_forecast_db` |

---

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Submit a pull request

---

## 📄 License

This project is for educational purposes - ICT654 Capstone Project.

---

## 👨‍💻 Author

**ICT654 Capstone Project**

---

## 🙏 Acknowledgments

- [OpenWeatherMap](https://openweathermap.org/) - Weather data API
- [Kaggle](https://www.kaggle.com/) - Global Weather Repository dataset
- [FastAPI](https://fastapi.tiangolo.com/) - Backend framework
- [Next.js](https://nextjs.org/) - Frontend framework
- [scikit-learn](https://scikit-learn.org/) - Machine Learning library

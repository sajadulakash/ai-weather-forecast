#!/usr/bin/env python3
"""
Weather Prediction Model Training Script
=========================================
This script trains the ML model using historical weather data from MySQL database.

Usage:
    python train_model.py

The trained model will be saved to: ml_models/trained_model.pkl
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from sqlalchemy import create_engine, text
from sklearn.ensemble import RandomForestRegressor, GradientBoostingRegressor
from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from sklearn.preprocessing import StandardScaler
import pickle
import json

# Database connection
DATABASE_URL = "mysql+pymysql://root:fringe_core@localhost:3306/weather_forecast_db"

class WeatherModelTrainer:
    def __init__(self):
        self.engine = create_engine(DATABASE_URL)
        self.model = None
        self.scaler = StandardScaler()
        # Save as realtime model (trained from MySQL + synthetic data)
        self.model_path = os.path.join(os.path.dirname(__file__), "realtime_model.pkl")
        self.scaler_path = os.path.join(os.path.dirname(__file__), "realtime_scaler.pkl")
        self.metadata_path = os.path.join(os.path.dirname(__file__), "realtime_model_metadata.json")
        
    def fetch_training_data(self):
        """Fetch historical weather data from MySQL database"""
        query = """
        SELECT 
            city_name,
            temperature,
            feels_like,
            humidity,
            pressure,
            wind_speed,
            wind_direction,
            weather_main,
            recorded_at
        FROM weather_records
        ORDER BY recorded_at
        """
        
        try:
            df = pd.read_sql(query, self.engine)
            print(f"📊 Fetched {len(df)} records from database")
            return df
        except Exception as e:
            print(f"❌ Error fetching data: {e}")
            return None
    
    def generate_synthetic_data(self, num_samples=5000):
        """Generate synthetic training data if not enough real data exists"""
        print(f"🔧 Generating {num_samples} synthetic training samples...")
        
        np.random.seed(42)
        
        # Generate dates for the past 2 years
        dates = pd.date_range(end=datetime.now(), periods=num_samples, freq='3H')
        
        # Cities with their typical temperature ranges
        cities = {
            'London': {'temp_base': 12, 'temp_range': 15, 'humidity_base': 75},
            'Sydney': {'temp_base': 22, 'temp_range': 12, 'humidity_base': 65},
            'Tokyo': {'temp_base': 16, 'temp_range': 20, 'humidity_base': 70},
            'New York': {'temp_base': 14, 'temp_range': 25, 'humidity_base': 60},
            'Paris': {'temp_base': 13, 'temp_range': 18, 'humidity_base': 72},
            'Dubai': {'temp_base': 30, 'temp_range': 15, 'humidity_base': 45},
            'Singapore': {'temp_base': 28, 'temp_range': 5, 'humidity_base': 85},
            'Mumbai': {'temp_base': 28, 'temp_range': 10, 'humidity_base': 75},
        }
        
        data = []
        for date in dates:
            city_name = np.random.choice(list(cities.keys()))
            city_info = cities[city_name]
            
            # Calculate seasonal temperature variation
            day_of_year = date.timetuple().tm_yday
            seasonal_factor = np.sin(2 * np.pi * (day_of_year - 80) / 365)  # Peak in summer
            
            # Add daily variation (warmer in afternoon)
            hour = date.hour
            daily_factor = np.sin(np.pi * (hour - 6) / 12) if 6 <= hour <= 18 else -0.5
            
            # Calculate temperature with noise
            temp = (city_info['temp_base'] + 
                   seasonal_factor * city_info['temp_range'] / 2 +
                   daily_factor * 5 +
                   np.random.normal(0, 2))
            
            # Other weather parameters
            humidity = np.clip(city_info['humidity_base'] + np.random.normal(0, 15), 20, 100)
            pressure = 1013 + np.random.normal(0, 15)
            wind_speed = np.abs(np.random.normal(5, 3))
            wind_direction = np.random.randint(0, 360)
            
            # Weather condition based on humidity and temperature
            if humidity > 80 and temp > 0:
                weather_main = 'Rain'
            elif humidity > 85:
                weather_main = 'Clouds'
            elif humidity < 40:
                weather_main = 'Clear'
            else:
                weather_main = np.random.choice(['Clear', 'Clouds', 'Rain'], p=[0.4, 0.4, 0.2])
            
            data.append({
                'city_name': city_name,
                'temperature': round(temp, 2),
                'feels_like': round(temp - wind_speed * 0.5, 2),
                'humidity': int(humidity),
                'pressure': int(pressure),
                'wind_speed': round(wind_speed, 2),
                'wind_direction': wind_direction,
                'weather_main': weather_main,
                'recorded_at': date
            })
        
        df = pd.DataFrame(data)
        print(f"✅ Generated synthetic data with {len(df)} samples")
        return df
    
    def prepare_features(self, df):
        """Prepare features for training"""
        df = df.copy()
        
        # Time-based features
        df['hour'] = df['recorded_at'].dt.hour
        df['day_of_week'] = df['recorded_at'].dt.dayofweek
        df['day_of_year'] = df['recorded_at'].dt.dayofyear
        df['month'] = df['recorded_at'].dt.month
        
        # Cyclical encoding for time features
        df['hour_sin'] = np.sin(2 * np.pi * df['hour'] / 24)
        df['hour_cos'] = np.cos(2 * np.pi * df['hour'] / 24)
        df['day_sin'] = np.sin(2 * np.pi * df['day_of_year'] / 365)
        df['day_cos'] = np.cos(2 * np.pi * df['day_of_year'] / 365)
        
        # City encoding (label encoding)
        city_mapping = {city: idx for idx, city in enumerate(df['city_name'].unique())}
        df['city_encoded'] = df['city_name'].map(city_mapping)
        
        # Weather encoding
        weather_mapping = {'Clear': 0, 'Clouds': 1, 'Rain': 2, 'Snow': 3, 'Mist': 4, 'Fog': 5}
        df['weather_encoded'] = df['weather_main'].map(weather_mapping).fillna(1)
        
        feature_columns = [
            'humidity', 'pressure', 'wind_speed', 'wind_direction',
            'hour_sin', 'hour_cos', 'day_sin', 'day_cos',
            'city_encoded', 'month', 'day_of_week'
        ]
        
        return df[feature_columns], df['temperature'], city_mapping, weather_mapping
    
    def train(self, df):
        """Train the weather prediction model"""
        print("\n🚀 Starting model training...")
        
        X, y, city_mapping, weather_mapping = self.prepare_features(df)
        
        # Split data
        X_train, X_test, y_train, y_test = train_test_split(
            X, y, test_size=0.2, random_state=42
        )
        
        # Scale features
        X_train_scaled = self.scaler.fit_transform(X_train)
        X_test_scaled = self.scaler.transform(X_test)
        
        # Train Random Forest model
        print("📈 Training Random Forest model...")
        self.model = RandomForestRegressor(
            n_estimators=200,
            max_depth=15,
            min_samples_split=5,
            min_samples_leaf=2,
            random_state=42,
            n_jobs=-1
        )
        self.model.fit(X_train_scaled, y_train)
        
        # Evaluate
        train_pred = self.model.predict(X_train_scaled)
        test_pred = self.model.predict(X_test_scaled)
        
        metrics = {
            'train_mae': mean_absolute_error(y_train, train_pred),
            'train_rmse': np.sqrt(mean_squared_error(y_train, train_pred)),
            'train_r2': r2_score(y_train, train_pred),
            'test_mae': mean_absolute_error(y_test, test_pred),
            'test_rmse': np.sqrt(mean_squared_error(y_test, test_pred)),
            'test_r2': r2_score(y_test, test_pred),
        }
        
        # Cross-validation
        cv_scores = cross_val_score(self.model, X_train_scaled, y_train, cv=5, scoring='neg_mean_absolute_error')
        metrics['cv_mae'] = -cv_scores.mean()
        metrics['cv_mae_std'] = cv_scores.std()
        
        # Feature importance
        feature_importance = dict(zip(X.columns, self.model.feature_importances_))
        
        print("\n" + "="*50)
        print("📊 MODEL TRAINING RESULTS")
        print("="*50)
        print(f"\n🎯 Training Metrics:")
        print(f"   MAE:  {metrics['train_mae']:.3f}°C")
        print(f"   RMSE: {metrics['train_rmse']:.3f}°C")
        print(f"   R²:   {metrics['train_r2']:.4f}")
        
        print(f"\n🧪 Test Metrics:")
        print(f"   MAE:  {metrics['test_mae']:.3f}°C")
        print(f"   RMSE: {metrics['test_rmse']:.3f}°C")
        print(f"   R²:   {metrics['test_r2']:.4f}")
        
        print(f"\n🔄 Cross-Validation (5-fold):")
        print(f"   MAE:  {metrics['cv_mae']:.3f}°C (± {metrics['cv_mae_std']:.3f})")
        
        print(f"\n📌 Top Feature Importances:")
        for feat, imp in sorted(feature_importance.items(), key=lambda x: x[1], reverse=True)[:5]:
            print(f"   {feat}: {imp:.4f}")
        
        # Save metadata
        metadata = {
            'trained_at': datetime.now().isoformat(),
            'num_samples': len(df),
            'metrics': metrics,
            'feature_importance': feature_importance,
            'city_mapping': city_mapping,
            'weather_mapping': weather_mapping,
            'feature_columns': list(X.columns)
        }
        
        return metrics, metadata
    
    def save_model(self, metadata):
        """Save the trained model, scaler, and metadata"""
        # Save model
        with open(self.model_path, 'wb') as f:
            pickle.dump(self.model, f)
        print(f"\n💾 Model saved to: {self.model_path}")
        
        # Save scaler
        with open(self.scaler_path, 'wb') as f:
            pickle.dump(self.scaler, f)
        print(f"💾 Scaler saved to: {self.scaler_path}")
        
        # Save metadata
        with open(self.metadata_path, 'w') as f:
            json.dump(metadata, f, indent=2, default=str)
        print(f"💾 Metadata saved to: {self.metadata_path}")
    
    def run(self, use_synthetic=True, min_samples=100):
        """Main training pipeline"""
        print("="*50)
        print("🌤️  WEATHER PREDICTION MODEL TRAINER")
        print("="*50)
        
        # Fetch real data
        real_data = self.fetch_training_data()
        
        if real_data is not None and len(real_data) >= min_samples:
            print(f"✅ Using {len(real_data)} real weather records for training")
            df = real_data
        elif use_synthetic:
            print(f"⚠️  Not enough real data ({len(real_data) if real_data is not None else 0} records)")
            df = self.generate_synthetic_data(5000)
            
            # Combine with real data if available
            if real_data is not None and len(real_data) > 0:
                df = pd.concat([df, real_data], ignore_index=True)
                print(f"📊 Combined: {len(df)} total samples (synthetic + real)")
        else:
            print("❌ Not enough data and synthetic generation disabled")
            return
        
        # Train model
        metrics, metadata = self.train(df)
        
        # Save everything
        self.save_model(metadata)
        
        print("\n" + "="*50)
        print("✅ TRAINING COMPLETE!")
        print("="*50)
        print("\nThe model is now ready to make predictions.")
        print("Restart the backend server to use the new model.")


if __name__ == "__main__":
    trainer = WeatherModelTrainer()
    trainer.run(use_synthetic=True, min_samples=100)

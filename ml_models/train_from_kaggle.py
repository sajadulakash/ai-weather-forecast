#!/usr/bin/env python3
"""
Train Weather Prediction Model from Kaggle Dataset
===================================================

This script trains the ML model using Kaggle weather datasets.

How to use:
1. Download a Kaggle weather dataset (CSV format)
2. Place it in: Project/ml_models/datasets/
3. Run: python train_from_kaggle.py

Recommended Kaggle Datasets:
- https://www.kaggle.com/datasets/selfishgene/historical-hourly-weather-data
- https://www.kaggle.com/datasets/muthuj7/weather-dataset
- https://www.kaggle.com/datasets/nelgiriyewithana/global-weather-repository
"""

import sys
import os
import glob
import pandas as pd
import numpy as np
from datetime import datetime
from sklearn.ensemble import RandomForestRegressor, GradientBoostingRegressor
from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from sklearn.preprocessing import StandardScaler, LabelEncoder
import pickle
import json

class KaggleModelTrainer:
    def __init__(self):
        self.base_path = os.path.dirname(os.path.abspath(__file__))
        self.dataset_path = os.path.join(self.base_path, "datasets")
        self.model_path = os.path.join(self.base_path, "trained_model.pkl")
        self.scaler_path = os.path.join(self.base_path, "scaler.pkl")
        self.metadata_path = os.path.join(self.base_path, "model_metadata.json")
        self.label_encoder_path = os.path.join(self.base_path, "label_encoder.pkl")
        
        self.model = None
        self.scaler = StandardScaler()
        self.label_encoder = LabelEncoder()
        
        # Create datasets folder if not exists
        os.makedirs(self.dataset_path, exist_ok=True)
    
    def find_datasets(self):
        """Find all CSV files in the datasets folder"""
        csv_files = glob.glob(os.path.join(self.dataset_path, "*.csv"))
        return csv_files
    
    def detect_columns(self, df):
        """Auto-detect column mappings for different dataset formats"""
        columns = df.columns.str.lower()
        
        mapping = {
            'temperature': None,
            'humidity': None,
            'pressure': None,
            'wind_speed': None,
            'city': None,
            'date': None,
            'condition': None
        }
        
        # Temperature detection
        for col in ['temperature_celsius', 'temperature', 'temp', 'temp_c', 'meantemp', 'avgtemp']:
            if col in columns:
                mapping['temperature'] = df.columns[list(columns).index(col)]
                break
        
        # Humidity detection
        for col in ['humidity', 'relative_humidity', 'humid', 'humidity_pct']:
            if col in columns:
                mapping['humidity'] = df.columns[list(columns).index(col)]
                break
        
        # Pressure detection
        for col in ['pressure', 'sea_level_pressure', 'sealevelpressure', 'pressure_mb', 'meanpressure']:
            if col in columns:
                mapping['pressure'] = df.columns[list(columns).index(col)]
                break
        
        # Wind speed detection
        for col in ['wind_speed', 'windspeed', 'wind', 'wind_kph', 'wind_mph']:
            if col in columns:
                mapping['wind_speed'] = df.columns[list(columns).index(col)]
                break
        
        # City detection
        for col in ['location_name', 'city', 'city_name', 'location', 'station', 'name', 'region']:
            if col in columns:
                mapping['city'] = df.columns[list(columns).index(col)]
                break
        
        # Date detection
        for col in ['last_updated', 'date', 'datetime', 'time', 'timestamp', 'date_time', 'dt']:
            if col in columns:
                mapping['date'] = df.columns[list(columns).index(col)]
                break
        
        # Condition detection
        for col in ['condition_text', 'condition', 'weather', 'weather_main', 'description', 'conditions']:
            if col in columns:
                mapping['condition'] = df.columns[list(columns).index(col)]
                break
        
        return mapping
    
    def load_and_prepare_data(self, csv_path):
        """Load CSV and prepare data for training"""
        print(f"\n📂 Loading: {os.path.basename(csv_path)}")
        
        # Try different encodings
        for encoding in ['utf-8', 'latin-1', 'iso-8859-1']:
            try:
                df = pd.read_csv(csv_path, encoding=encoding)
                break
            except:
                continue
        
        print(f"   Rows: {len(df):,}, Columns: {len(df.columns)}")
        print(f"   Columns: {list(df.columns)}")
        
        # Detect column mapping
        mapping = self.detect_columns(df)
        print(f"\n📋 Detected mappings:")
        for key, val in mapping.items():
            print(f"   {key}: {val}")
        
        # Check if temperature column exists
        if mapping['temperature'] is None:
            print("❌ Could not find temperature column!")
            print("\nPlease rename your columns to include one of:")
            print("   temperature, temp, temperature_celsius, temp_c, meantemp")
            return None
        
        # Prepare dataframe
        prepared_df = pd.DataFrame()
        
        # Temperature (required)
        prepared_df['temperature'] = pd.to_numeric(df[mapping['temperature']], errors='coerce')
        
        # Optional columns with defaults
        if mapping['humidity']:
            prepared_df['humidity'] = pd.to_numeric(df[mapping['humidity']], errors='coerce')
        else:
            prepared_df['humidity'] = 70  # Default
        
        if mapping['pressure']:
            prepared_df['pressure'] = pd.to_numeric(df[mapping['pressure']], errors='coerce')
        else:
            prepared_df['pressure'] = 1013  # Default
        
        if mapping['wind_speed']:
            prepared_df['wind_speed'] = pd.to_numeric(df[mapping['wind_speed']], errors='coerce')
        else:
            prepared_df['wind_speed'] = 5  # Default
        
        if mapping['city']:
            prepared_df['city'] = df[mapping['city']].astype(str)
        else:
            prepared_df['city'] = 'Unknown'
        
        if mapping['date']:
            prepared_df['date'] = pd.to_datetime(df[mapping['date']], errors='coerce')
        else:
            # Generate synthetic dates
            prepared_df['date'] = pd.date_range(end=datetime.now(), periods=len(df), freq='H')
        
        # Drop rows with missing temperature
        prepared_df = prepared_df.dropna(subset=['temperature'])
        
        # Fill other NaN values
        prepared_df = prepared_df.fillna({
            'humidity': 70,
            'pressure': 1013,
            'wind_speed': 5
        })
        
        print(f"\n✅ Prepared {len(prepared_df):,} valid samples")
        return prepared_df
    
    def engineer_features(self, df):
        """Create features for model training"""
        df = df.copy()
        
        # Time-based features
        df['hour'] = df['date'].dt.hour
        df['day_of_week'] = df['date'].dt.dayofweek
        df['day_of_year'] = df['date'].dt.dayofyear
        df['month'] = df['date'].dt.month
        df['year'] = df['date'].dt.year
        
        # Cyclical encoding
        df['hour_sin'] = np.sin(2 * np.pi * df['hour'] / 24)
        df['hour_cos'] = np.cos(2 * np.pi * df['hour'] / 24)
        df['day_sin'] = np.sin(2 * np.pi * df['day_of_year'] / 365)
        df['day_cos'] = np.cos(2 * np.pi * df['day_of_year'] / 365)
        df['month_sin'] = np.sin(2 * np.pi * df['month'] / 12)
        df['month_cos'] = np.cos(2 * np.pi * df['month'] / 12)
        
        # City encoding
        df['city_encoded'] = self.label_encoder.fit_transform(df['city'])
        
        # Lag features (previous values)
        df['temp_lag_1'] = df.groupby('city')['temperature'].shift(1)
        df['temp_lag_24'] = df.groupby('city')['temperature'].shift(24)  # Same hour yesterday
        df['humidity_lag_1'] = df.groupby('city')['humidity'].shift(1)
        
        # Rolling features
        df['temp_rolling_mean_24'] = df.groupby('city')['temperature'].transform(
            lambda x: x.rolling(24, min_periods=1).mean()
        )
        df['temp_rolling_std_24'] = df.groupby('city')['temperature'].transform(
            lambda x: x.rolling(24, min_periods=1).std()
        )
        
        # Fill NaN from lag/rolling features
        df = df.fillna(method='bfill').fillna(method='ffill')
        
        return df
    
    def train(self, df):
        """Train the model"""
        print("\n🚀 Engineering features...")
        df = self.engineer_features(df)
        
        feature_columns = [
            'humidity', 'pressure', 'wind_speed',
            'hour_sin', 'hour_cos', 'day_sin', 'day_cos',
            'month_sin', 'month_cos', 'city_encoded',
            'month', 'day_of_week',
            'temp_lag_1', 'temp_lag_24', 'humidity_lag_1',
            'temp_rolling_mean_24', 'temp_rolling_std_24'
        ]
        
        X = df[feature_columns]
        y = df['temperature']
        
        # Remove any remaining NaN
        mask = ~(X.isna().any(axis=1) | y.isna())
        X = X[mask]
        y = y[mask]
        
        print(f"📊 Training samples: {len(X):,}")
        
        # Split data
        X_train, X_test, y_train, y_test = train_test_split(
            X, y, test_size=0.2, random_state=42
        )
        
        # Scale features
        X_train_scaled = self.scaler.fit_transform(X_train)
        X_test_scaled = self.scaler.transform(X_test)
        
        # Train model
        print("\n📈 Training Random Forest model...")
        self.model = RandomForestRegressor(
            n_estimators=200,
            max_depth=20,
            min_samples_split=5,
            min_samples_leaf=2,
            random_state=42,
            n_jobs=-1,
            verbose=1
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
        
        # Feature importance
        feature_importance = dict(zip(feature_columns, self.model.feature_importances_))
        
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
        
        print(f"\n📌 Top Feature Importances:")
        for feat, imp in sorted(feature_importance.items(), key=lambda x: x[1], reverse=True)[:7]:
            print(f"   {feat}: {imp:.4f}")
        
        # Get city mapping
        city_mapping = dict(zip(
            self.label_encoder.classes_,
            range(len(self.label_encoder.classes_))
        ))
        
        metadata = {
            'trained_at': datetime.now().isoformat(),
            'data_source': 'kaggle',
            'num_samples': len(df),
            'metrics': metrics,
            'feature_columns': feature_columns,
            'feature_importance': feature_importance,
            'city_mapping': city_mapping,
            'cities_trained': list(self.label_encoder.classes_)
        }
        
        return metadata
    
    def save_model(self, metadata):
        """Save model, scaler, and metadata"""
        # Backup existing model
        if os.path.exists(self.model_path):
            backup_path = self.model_path.replace('.pkl', '_backup.pkl')
            os.rename(self.model_path, backup_path)
            print(f"\n📦 Backed up existing model to: {os.path.basename(backup_path)}")
        
        # Save model
        with open(self.model_path, 'wb') as f:
            pickle.dump(self.model, f)
        print(f"💾 Model saved to: {self.model_path}")
        
        # Save scaler
        with open(self.scaler_path, 'wb') as f:
            pickle.dump(self.scaler, f)
        print(f"💾 Scaler saved to: {self.scaler_path}")
        
        # Save label encoder
        with open(self.label_encoder_path, 'wb') as f:
            pickle.dump(self.label_encoder, f)
        print(f"💾 Label encoder saved to: {self.label_encoder_path}")
        
        # Save metadata
        with open(self.metadata_path, 'w') as f:
            json.dump(metadata, f, indent=2, default=str)
        print(f"💾 Metadata saved to: {self.metadata_path}")
    
    def run(self):
        """Main training pipeline"""
        print("="*60)
        print("🌤️  KAGGLE WEATHER MODEL TRAINER")
        print("="*60)
        
        # Find datasets
        csv_files = self.find_datasets()
        
        if not csv_files:
            print(f"\n❌ No CSV files found in: {self.dataset_path}")
            print("\nTo use Kaggle data:")
            print("1. Go to https://www.kaggle.com/datasets")
            print("2. Search for 'weather historical data'")
            print("3. Download a CSV dataset")
            print(f"4. Place it in: {self.dataset_path}")
            print("5. Run this script again")
            print("\nRecommended datasets:")
            print("  - selfishgene/historical-hourly-weather-data")
            print("  - muthuj7/weather-dataset")
            print("  - nelgiriyewithana/global-weather-repository")
            return
        
        print(f"\n📁 Found {len(csv_files)} dataset(s):")
        for f in csv_files:
            print(f"   - {os.path.basename(f)}")
        
        # Load and combine all datasets
        all_data = []
        for csv_file in csv_files:
            df = self.load_and_prepare_data(csv_file)
            if df is not None:
                all_data.append(df)
        
        if not all_data:
            print("\n❌ Could not load any valid data")
            return
        
        # Combine all datasets
        combined_df = pd.concat(all_data, ignore_index=True)
        print(f"\n📊 Total combined samples: {len(combined_df):,}")
        
        # Train model
        metadata = self.train(combined_df)
        
        # Save
        self.save_model(metadata)
        
        print("\n" + "="*60)
        print("✅ KAGGLE MODEL TRAINING COMPLETE!")
        print("="*60)
        print("\nThe model is now integrated with your system.")
        print("Restart the backend server to use the new model:")
        print("  pkill -f uvicorn && cd backend && uvicorn app.main:app --port 5757")


if __name__ == "__main__":
    trainer = KaggleModelTrainer()
    trainer.run()

import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestRegressor
from sklearn.model_selection import train_test_split
from sklearn.metrics import mean_absolute_error, mean_squared_error
import pickle
import os

class WeatherPredictor:
    def __init__(self):
        self.model = None
        self.model_path = "ml_models/trained_model.pkl"
    
    def prepare_features(self, df: pd.DataFrame):
        """Prepare features for training/prediction"""
        # Extract time-based features
        df['day_of_year'] = df['date'].dt.dayofyear
        df['month'] = df['date'].dt.month
        df['day_of_week'] = df['date'].dt.dayofweek
        
        features = ['day_of_year', 'month', 'day_of_week', 
                    'humidity', 'pressure', 'wind_speed']
        return df[features]
    
    def train(self, historical_data: pd.DataFrame):
        """Train the weather prediction model"""
        X = self.prepare_features(historical_data)
        y = historical_data['temperature']
        
        X_train, X_test, y_train, y_test = train_test_split(
            X, y, test_size=0.2, random_state=42
        )
        
        self.model = RandomForestRegressor(
            n_estimators=100,
            max_depth=10,
            random_state=42
        )
        self.model.fit(X_train, y_train)
        
        # Evaluate
        predictions = self.model.predict(X_test)
        mae = mean_absolute_error(y_test, predictions)
        rmse = np.sqrt(mean_squared_error(y_test, predictions))
        
        return {"mae": mae, "rmse": rmse}
    
    def predict(self, features: pd.DataFrame):
        """Make weather predictions"""
        if self.model is None:
            self.load_model()
        return self.model.predict(features)
    
    def save_model(self):
        """Save trained model to file"""
        with open(self.model_path, 'wb') as f:
            pickle.dump(self.model, f)
    
    def load_model(self):
        """Load trained model from file"""
        if os.path.exists(self.model_path):
            with open(self.model_path, 'rb') as f:
                self.model = pickle.load(f)
        else:
            raise FileNotFoundError("No trained model found. Train the model first.")

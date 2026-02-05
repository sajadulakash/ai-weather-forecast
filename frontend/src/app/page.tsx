'use client';

import { useState, useEffect, useRef } from 'react';
import {
  TemperatureChart,
  HumidityChart,
  PrecipitationChart,
  PredictionTemperatureChart,
  ConfidenceChart,
  WeatherDistributionChart,
  WeatherStatsCard,
} from './components/Charts';

interface WeatherData {
  city: string;
  country: string;
  temperature: {
    current: number;
    feels_like: number;
    min: number;
    max: number;
  };
  humidity: number;
  pressure: number;
  wind: {
    speed: number;
    direction: number;
  };
  weather: {
    main: string;
    description: string;
    icon: string;
  };
  clouds: number;
  timestamp: string;
}

interface Prediction {
  date: string;
  day_name: string;
  temperature: {
    predicted: number;
    min: number;
    max: number;
  };
  humidity: number;
  condition: string;
  icon: string;
  confidence: number;
  precipitation_probability: number;
}

interface ModelInfo {
  model_type: string;
  model_name: string;
  accuracy: number;
  mae: number;
  samples: number;
  trained_at: string;
}

interface PredictionData {
  city: string;
  country: string;
  model_info: ModelInfo;
  predictions: Prediction[];
}

interface ForecastItem {
  datetime: string;
  temperature: {
    current: number;
    feels_like: number;
  };
  humidity: number;
  weather: {
    main: string;
    description: string;
  };
  pop: number;
}

interface ForecastData {
  city: string;
  country: string;
  forecasts: ForecastItem[];
}

const API_URL = 'http://localhost:5757';

export default function Home() {
  const [city, setCity] = useState('');
  const [weather, setWeather] = useState<WeatherData | null>(null);
  const [predictions, setPredictions] = useState<PredictionData | null>(null);
  const [forecast, setForecast] = useState<ForecastData | null>(null);
  const [loading, setLoading] = useState(false);
  const [activeTab, setActiveTab] = useState<'current' | 'forecast' | 'prediction' | 'charts'>('current');
  const [error, setError] = useState<string | null>(null);
  
  // Model selection state
  const [selectedModel, setSelectedModel] = useState<'historical' | 'realtime'>('historical');
  const [modelLoading, setModelLoading] = useState(false);
  
  // Autocomplete state
  const [suggestions, setSuggestions] = useState<string[]>([]);
  const [showSuggestions, setShowSuggestions] = useState(false);
  const [selectedIndex, setSelectedIndex] = useState(-1);
  const inputRef = useRef<HTMLInputElement>(null);
  const suggestionsRef = useRef<HTMLDivElement>(null);

  // Fetch city suggestions
  useEffect(() => {
    const fetchSuggestions = async () => {
      if (city.length < 1) {
        setSuggestions([]);
        setShowSuggestions(false);
        return;
      }
      
      try {
        const res = await fetch(`${API_URL}/api/weather/suggestions?q=${encodeURIComponent(city)}`);
        if (res.ok) {
          const data = await res.json();
          setSuggestions(data.suggestions || []);
          setShowSuggestions(data.suggestions?.length > 0);
        }
      } catch (err) {
        console.error('Error fetching suggestions:', err);
      }
    };

    const debounceTimer = setTimeout(fetchSuggestions, 150);
    return () => clearTimeout(debounceTimer);
  }, [city]);

  // Close suggestions when clicking outside
  useEffect(() => {
    const handleClickOutside = (event: MouseEvent) => {
      if (
        suggestionsRef.current && 
        !suggestionsRef.current.contains(event.target as Node) &&
        inputRef.current &&
        !inputRef.current.contains(event.target as Node)
      ) {
        setShowSuggestions(false);
      }
    };

    document.addEventListener('mousedown', handleClickOutside);
    return () => document.removeEventListener('mousedown', handleClickOutside);
  }, []);

  const handleInputChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    setCity(e.target.value);
    setSelectedIndex(-1);
  };

  const handleKeyDown = (e: React.KeyboardEvent<HTMLInputElement>) => {
    if (!showSuggestions || suggestions.length === 0) {
      if (e.key === 'Enter') {
        searchWeather();
      }
      return;
    }

    switch (e.key) {
      case 'ArrowDown':
        e.preventDefault();
        setSelectedIndex(prev => (prev < suggestions.length - 1 ? prev + 1 : prev));
        break;
      case 'ArrowUp':
        e.preventDefault();
        setSelectedIndex(prev => (prev > 0 ? prev - 1 : -1));
        break;
      case 'Enter':
        e.preventDefault();
        if (selectedIndex >= 0) {
          selectSuggestion(suggestions[selectedIndex]);
        } else {
          setShowSuggestions(false);
          searchWeather();
        }
        break;
      case 'Escape':
        setShowSuggestions(false);
        break;
    }
  };

  const selectSuggestion = (selectedCity: string) => {
    setCity(selectedCity);
    setShowSuggestions(false);
    setSelectedIndex(-1);
    // Auto-search after selection
    setTimeout(() => {
      searchWeatherForCity(selectedCity);
    }, 100);
  };

  const searchWeatherForCity = async (searchCity: string) => {
    if (!searchCity.trim()) return;
    setLoading(true);
    setError(null);
    
    try {
      const [weatherRes, forecastRes, predictionRes] = await Promise.all([
        fetch(`${API_URL}/api/weather/current/${searchCity}`),
        fetch(`${API_URL}/api/weather/forecast/${searchCity}?days=5`),
        fetch(`${API_URL}/api/prediction/${searchCity}?days=7&model=${selectedModel}`)
      ]);

      if (!weatherRes.ok) throw new Error('City not found');

      const [weatherData, forecastData, predictionData] = await Promise.all([
        weatherRes.json(),
        forecastRes.json(),
        predictionRes.json()
      ]);

      setWeather(weatherData);
      setForecast(forecastData);
      setPredictions(predictionData);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to fetch weather data');
      setWeather(null);
      setForecast(null);
      setPredictions(null);
    }
    setLoading(false);
  };

  const searchWeather = async () => {
    if (!city.trim()) return;
    setLoading(true);
    setError(null);
    
    try {
      // Fetch all data in parallel
      const [weatherRes, forecastRes, predictionRes] = await Promise.all([
        fetch(`${API_URL}/api/weather/current/${city}`),
        fetch(`${API_URL}/api/weather/forecast/${city}?days=5`),
        fetch(`${API_URL}/api/prediction/${city}?days=7&model=${selectedModel}`)
      ]);

      if (!weatherRes.ok) throw new Error('City not found');

      const [weatherData, forecastData, predictionData] = await Promise.all([
        weatherRes.json(),
        forecastRes.json(),
        predictionRes.json()
      ]);

      setWeather(weatherData);
      setForecast(forecastData);
      setPredictions(predictionData);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to fetch weather data');
      setWeather(null);
      setForecast(null);
      setPredictions(null);
    }
    setLoading(false);
  };

  const getWeatherIcon = (condition: string) => {
    const icons: { [key: string]: string } = {
      'Clear': '☀️',
      'Sunny': '☀️',
      'Clouds': '☁️',
      'Cloudy': '☁️',
      'Partly Cloudy': '⛅',
      'Rain': '🌧️',
      'Rainy': '🌧️',
      'Thunderstorm': '⛈️',
      'Snow': '❄️',
      'Mist': '🌫️',
      'Fog': '🌫️'
    };
    return icons[condition] || '🌤️';
  };

  // Function to change model and refresh predictions
  const handleModelChange = async (newModel: 'historical' | 'realtime') => {
    setSelectedModel(newModel);
    if (weather) {
      setModelLoading(true);
      try {
        const predictionRes = await fetch(
          `${API_URL}/api/prediction/${weather.city}?days=7&model=${newModel}`
        );
        if (predictionRes.ok) {
          const predictionData = await predictionRes.json();
          setPredictions(predictionData);
        }
      } catch (err) {
        console.error('Error fetching predictions:', err);
      }
      setModelLoading(false);
    }
  };

  const getWindDirection = (deg: number) => {
    const directions = ['N', 'NE', 'E', 'SE', 'S', 'SW', 'W', 'NW'];
    return directions[Math.round(deg / 45) % 8];
  };

  return (
    <main className="min-h-screen bg-gradient-to-br from-gray-900 via-slate-800 to-indigo-900 p-4 md:p-8">
      <div className="max-w-6xl mx-auto">
        {/* Header */}
        <div className="text-center mb-8">
          <h1 className="text-4xl md:text-5xl font-bold text-white mb-2">
            🌙 AI Weather Forecast
          </h1>
          <p className="text-gray-300">Real-Time Weather with AI-Powered Predictions</p>
        </div>

        {/* Search Section */}
        <div className="bg-slate-800/50 backdrop-blur-lg rounded-2xl p-6 mb-8 shadow-xl border border-slate-700/50 relative z-50">
          <div className="flex flex-col md:flex-row gap-4">
            <div className="flex-1 relative">
              <input
                ref={inputRef}
                type="text"
                value={city}
                onChange={handleInputChange}
                onKeyDown={handleKeyDown}
                onFocus={() => suggestions.length > 0 && setShowSuggestions(true)}
                placeholder="Enter city name (e.g., Sydney, London, Tokyo)..."
                className="w-full p-4 rounded-xl bg-slate-700/80 text-white placeholder-gray-400 focus:outline-none focus:ring-4 focus:ring-indigo-500/50 text-lg border border-slate-600"
                autoComplete="off"
              />
              {/* Suggestions Dropdown */}
              {showSuggestions && suggestions.length > 0 && (
                <div 
                  ref={suggestionsRef}
                  className="absolute z-[9999] w-full mt-2 bg-slate-800 rounded-xl shadow-2xl border border-slate-600 overflow-hidden"
                  style={{ top: '100%' }}
                >
                  {suggestions.map((suggestion, index) => (
                    <button
                      key={suggestion}
                      onClick={() => selectSuggestion(suggestion)}
                      className={`w-full px-4 py-3 text-left flex items-center gap-3 transition-colors ${
                        index === selectedIndex 
                          ? 'bg-indigo-600 text-white' 
                          : 'hover:bg-slate-700 text-gray-200'
                      }`}
                    >
                      <span className="text-xl">📍</span>
                      <span className="font-medium">{suggestion}</span>
                    </button>
                  ))}
                </div>
              )}
            </div>
            <button
              onClick={searchWeather}
              disabled={loading}
              className="px-8 py-4 bg-indigo-500 text-white font-bold rounded-xl hover:bg-indigo-600 transition-all transform hover:scale-105 disabled:opacity-50 disabled:transform-none"
            >
              {loading ? (
                <span className="flex items-center gap-2">
                  <svg className="animate-spin h-5 w-5" viewBox="0 0 24 24">
                    <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4" fill="none" />
                    <path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4z" />
                  </svg>
                  Searching...
                </span>
              ) : '🔍 Search'}
            </button>
          </div>
          {error && (
            <div className="mt-4 p-3 bg-red-500/20 border border-red-300 rounded-lg text-white">
              ⚠️ {error}
            </div>
          )}
        </div>

        {/* Weather Results */}
        {weather && (
          <>
            {/* Tab Navigation */}
            <div className="flex gap-2 mb-6 overflow-x-auto pb-2">
              {[
                { id: 'current', label: '🌡️ Current Weather', color: 'from-indigo-500 to-purple-600' },
                { id: 'forecast', label: '📅 5-Day Forecast', color: 'from-slate-500 to-gray-600' },
                { id: 'prediction', label: '🤖 AI Prediction', color: 'from-violet-500 to-indigo-600' },
                { id: 'charts', label: '📊 Charts & Analysis', color: 'from-cyan-500 to-blue-600' }
              ].map((tab) => (
                <button
                  key={tab.id}
                  onClick={() => setActiveTab(tab.id as typeof activeTab)}
                  className={`px-6 py-3 rounded-xl font-semibold whitespace-nowrap transition-all ${
                    activeTab === tab.id
                      ? `bg-gradient-to-r ${tab.color} text-white shadow-lg transform scale-105`
                      : 'bg-white/20 text-white hover:bg-slate-700'
                  }`}
                >
                  {tab.label}
                </button>
              ))}
            </div>

            {/* Current Weather Tab */}
            {activeTab === 'current' && weather && (
              <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
                {/* Main Weather Card */}
                <div className="lg:col-span-2 bg-slate-800/50 backdrop-blur-lg rounded-2xl border border-slate-700/50 p-8 shadow-xl">
                  <div className="flex items-center justify-between mb-6">
                    <div>
                      <h2 className="text-3xl font-bold text-white">{weather.city}, {weather.country}</h2>
                      <p className="text-white/70">{new Date(weather.timestamp).toLocaleString()}</p>
                    </div>
                    <div className="text-7xl">{getWeatherIcon(weather.weather.main)}</div>
                  </div>
                  
                  <div className="flex items-end gap-4 mb-6">
                    <span className="text-8xl font-bold text-white">{Math.round(weather.temperature.current)}°</span>
                    <div className="text-white/80 pb-4">
                      <p className="text-xl capitalize">{weather.weather.description}</p>
                      <p>Feels like {Math.round(weather.temperature.feels_like)}°C</p>
                    </div>
                  </div>

                  <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
                    <div className="bg-slate-700/50 rounded-xl p-4 text-center">
                      <p className="text-white/60 text-sm">High / Low</p>
                      <p className="text-white text-xl font-bold">
                        {Math.round(weather.temperature.max)}° / {Math.round(weather.temperature.min)}°
                      </p>
                    </div>
                    <div className="bg-slate-700/50 rounded-xl p-4 text-center">
                      <p className="text-white/60 text-sm">💧 Humidity</p>
                      <p className="text-white text-xl font-bold">{weather.humidity}%</p>
                    </div>
                    <div className="bg-slate-700/50 rounded-xl p-4 text-center">
                      <p className="text-white/60 text-sm">💨 Wind</p>
                      <p className="text-white text-xl font-bold">
                        {weather.wind.speed} m/s {getWindDirection(weather.wind.direction)}
                      </p>
                    </div>
                    <div className="bg-slate-700/50 rounded-xl p-4 text-center">
                      <p className="text-white/60 text-sm">🌡️ Pressure</p>
                      <p className="text-white text-xl font-bold">{weather.pressure} hPa</p>
                    </div>
                  </div>
                </div>

                {/* Side Info Card */}
                <div className="bg-slate-800/50 backdrop-blur-lg rounded-2xl border border-slate-700/50 p-6 shadow-xl">
                  <h3 className="text-xl font-bold text-white mb-4">☁️ Conditions</h3>
                  <div className="space-y-4">
                    <div className="flex justify-between items-center">
                      <span className="text-white/70">Cloud Cover</span>
                      <span className="text-white font-bold">{weather.clouds}%</span>
                    </div>
                    <div className="w-full bg-white/20 rounded-full h-3">
                      <div 
                        className="bg-white rounded-full h-3 transition-all"
                        style={{ width: `${weather.clouds}%` }}
                      />
                    </div>
                    
                    <div className="flex justify-between items-center mt-6">
                      <span className="text-white/70">Humidity</span>
                      <span className="text-white font-bold">{weather.humidity}%</span>
                    </div>
                    <div className="w-full bg-white/20 rounded-full h-3">
                      <div 
                        className="bg-blue-400 rounded-full h-3 transition-all"
                        style={{ width: `${weather.humidity}%` }}
                      />
                    </div>

                    <div className="mt-8 p-4 bg-slate-700/50 rounded-xl">
                      <p className="text-white/60 text-sm mb-1">Weather</p>
                      <p className="text-white text-lg font-semibold capitalize">
                        {weather.weather.main} - {weather.weather.description}
                      </p>
                    </div>
                  </div>
                </div>
              </div>
            )}

            {/* Forecast Tab */}
            {activeTab === 'forecast' && forecast && (
              <div className="bg-slate-800/50 backdrop-blur-lg rounded-2xl border border-slate-700/50 p-6 shadow-xl">
                <h3 className="text-2xl font-bold text-white mb-6">
                  📅 5-Day Weather Forecast for {forecast.city}
                </h3>
                <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-5 gap-4">
                  {forecast.forecasts.map((day: any, idx: number) => (
                    <div key={idx} className="bg-slate-700/50 rounded-xl p-5 hover:bg-slate-700/70 transition-all text-center">
                      <p className="text-white font-bold text-lg">{day.day_name}</p>
                      <p className="text-white/60 text-sm mb-3">
                        {new Date(day.date).toLocaleDateString('en-US', { month: 'short', day: 'numeric' })}
                      </p>
                      <div className="text-5xl my-4">{getWeatherIcon(day.weather.main)}</div>
                      <div className="space-y-1">
                        <p className="text-white text-3xl font-bold">{day.temperature.max}°C</p>
                        <p className="text-white/60 text-lg">{day.temperature.min}°C</p>
                      </div>
                      <p className="text-white/70 text-sm capitalize mt-2">{day.weather.description}</p>
                      <div className="mt-4 pt-4 border-t border-white/20 space-y-2">
                        <div className="flex justify-between text-white/70 text-sm">
                          <span>💧 Humidity</span>
                          <span className="text-white">{day.humidity}%</span>
                        </div>
                        <div className="flex justify-between text-white/70 text-sm">
                          <span>🌧️ Rain</span>
                          <span className="text-white">{day.pop}%</span>
                        </div>
                        <div className="flex justify-between text-white/70 text-sm">
                          <span>💨 Wind</span>
                          <span className="text-white">{day.wind.speed} m/s</span>
                        </div>
                      </div>
                    </div>
                  ))}
                </div>
              </div>
            )}

            {/* AI Prediction Tab */}
            {activeTab === 'prediction' && predictions && (
              <div className="space-y-6">
                {/* Model Selection */}
                <div className="bg-slate-800/50 backdrop-blur-lg rounded-2xl border border-slate-700/50 p-6 shadow-xl">
                  <h3 className="text-xl font-bold text-white mb-4 flex items-center gap-2">
                    🧠 Select AI Model
                  </h3>
                  <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                    {/* Historical Model Card */}
                    <button
                      onClick={() => handleModelChange('historical')}
                      disabled={modelLoading}
                      className={`p-5 rounded-xl border-2 transition-all text-left ${
                        selectedModel === 'historical'
                          ? 'border-indigo-500 bg-indigo-500/20 shadow-lg shadow-indigo-500/20'
                          : 'border-slate-600 bg-slate-700/30 hover:border-slate-500 hover:bg-slate-700/50'
                      }`}
                    >
                      <div className="flex items-center gap-3 mb-2">
                        <span className="text-3xl">📚</span>
                        <div>
                          <h4 className="text-white font-bold text-lg">Historical Model</h4>
                          <p className="text-white/60 text-sm">Global Weather Dataset</p>
                        </div>
                        {selectedModel === 'historical' && (
                          <span className="ml-auto bg-indigo-500 text-white text-xs px-2 py-1 rounded-full">Active</span>
                        )}
                      </div>
                      {/* ML Algorithm Badge */}
                      <div className="mb-3 inline-flex items-center gap-2 bg-indigo-600/30 px-3 py-1.5 rounded-lg">
                        <span className="text-lg">🌲</span>
                        <span className="text-indigo-300 font-semibold text-sm">Random Forest Regressor</span>
                        <span className="text-white/50 text-xs">(200 trees)</span>
                      </div>
                      <div className="mt-3 space-y-2">
                        <div className="flex justify-between text-sm">
                          <span className="text-white/60">Training Samples</span>
                          <span className="text-white font-semibold">122,381</span>
                        </div>
                        <div className="flex justify-between text-sm">
                          <span className="text-white/60">Accuracy (R²)</span>
                          <span className="text-green-400 font-semibold">96.64%</span>
                        </div>
                        <div className="flex justify-between text-sm">
                          <span className="text-white/60">Data Source</span>
                          <span className="text-white">190+ Countries</span>
                        </div>
                      </div>
                    </button>

                    {/* Realtime Model Card */}
                    <button
                      onClick={() => handleModelChange('realtime')}
                      disabled={modelLoading}
                      className={`p-5 rounded-xl border-2 transition-all text-left ${
                        selectedModel === 'realtime'
                          ? 'border-cyan-500 bg-cyan-500/20 shadow-lg shadow-cyan-500/20'
                          : 'border-slate-600 bg-slate-700/30 hover:border-slate-500 hover:bg-slate-700/50'
                      }`}
                    >
                      <div className="flex items-center gap-3 mb-2">
                        <span className="text-3xl">🔄</span>
                        <div>
                          <h4 className="text-white font-bold text-lg">Real-Time Model</h4>
                          <p className="text-white/60 text-sm">User Searches + Synthetic</p>
                        </div>
                        {selectedModel === 'realtime' && (
                          <span className="ml-auto bg-cyan-500 text-white text-xs px-2 py-1 rounded-full">Active</span>
                        )}
                      </div>
                      {/* ML Algorithm Badge */}
                      <div className="mb-3 inline-flex items-center gap-2 bg-cyan-600/30 px-3 py-1.5 rounded-lg">
                        <span className="text-lg">🌲</span>
                        <span className="text-cyan-300 font-semibold text-sm">Random Forest Regressor</span>
                        <span className="text-white/50 text-xs">(200 trees)</span>
                      </div>
                      <div className="mt-3 space-y-2">
                        <div className="flex justify-between text-sm">
                          <span className="text-white/60">Training Samples</span>
                          <span className="text-white font-semibold">5,012</span>
                        </div>
                        <div className="flex justify-between text-sm">
                          <span className="text-white/60">Accuracy (R²)</span>
                          <span className="text-yellow-400 font-semibold">94.61%</span>
                        </div>
                        <div className="flex justify-between text-sm">
                          <span className="text-white/60">Data Source</span>
                          <span className="text-white">MySQL + Live</span>
                        </div>
                      </div>
                    </button>
                  </div>
                  
                  {modelLoading && (
                    <div className="mt-4 flex items-center justify-center gap-2 text-white/70">
                      <svg className="animate-spin h-5 w-5" viewBox="0 0 24 24">
                        <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4" fill="none" />
                        <path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4z" />
                      </svg>
                      Switching model...
                    </div>
                  )}
                </div>

                {/* Model Info Banner */}
                <div className={`backdrop-blur-lg rounded-2xl p-6 shadow-xl border ${
                  selectedModel === 'historical' 
                    ? 'bg-gradient-to-r from-indigo-500/30 to-purple-500/30 border-indigo-500/30' 
                    : 'bg-gradient-to-r from-cyan-500/30 to-blue-500/30 border-cyan-500/30'
                }`}>
                  <div className="flex items-center gap-3 mb-2">
                    <span className="text-3xl">🤖</span>
                    <h3 className="text-xl font-bold text-white">
                      {predictions.model_info?.model_name || 'AI-Powered Predictions'}
                    </h3>
                  </div>
                  <div className="grid grid-cols-2 md:grid-cols-4 gap-4 mt-4">
                    <div className="bg-white/10 rounded-lg p-3 text-center">
                      <p className="text-white/60 text-xs">Model Type</p>
                      <p className="text-white font-semibold">{predictions.model_info?.model_type || 'N/A'}</p>
                    </div>
                    <div className="bg-white/10 rounded-lg p-3 text-center">
                      <p className="text-white/60 text-xs">Accuracy</p>
                      <p className="text-white font-semibold">{predictions.model_info?.accuracy || 0}%</p>
                    </div>
                    <div className="bg-white/10 rounded-lg p-3 text-center">
                      <p className="text-white/60 text-xs">MAE (Error)</p>
                      <p className="text-white font-semibold">±{predictions.model_info?.mae || 0}°C</p>
                    </div>
                    <div className="bg-white/10 rounded-lg p-3 text-center">
                      <p className="text-white/60 text-xs">Training Samples</p>
                      <p className="text-white font-semibold">{(predictions.model_info?.samples || 0).toLocaleString()}</p>
                    </div>
                  </div>
                  <p className="text-white/50 text-sm mt-3">
                    ⚠️ AI predictions are estimates based on historical patterns and current conditions
                  </p>
                </div>

                {/* Predictions Grid */}
                <div className="bg-slate-800/50 backdrop-blur-lg rounded-2xl border border-slate-700/50 p-6 shadow-xl">
                  <h3 className="text-2xl font-bold text-white mb-6">
                    🔮 7-Day AI Forecast for {predictions.city}
                  </h3>
                  <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 xl:grid-cols-7 gap-4">
                    {predictions.predictions.map((pred, idx) => (
                      <div 
                        key={idx} 
                        className="bg-gradient-to-b from-white/20 to-white/5 rounded-xl p-4 hover:from-white/30 transition-all border border-white/10"
                      >
                        <p className="text-white font-bold">{pred.day_name}</p>
                        <p className="text-white/60 text-sm">{pred.date}</p>
                        <div className="text-4xl my-3">{pred.icon}</div>
                        <p className="text-white text-2xl font-bold">{Math.round(pred.temperature.predicted)}°C</p>
                        <p className="text-white/50 text-xs">
                          H: {Math.round(pred.temperature.max)}° L: {Math.round(pred.temperature.min)}°
                        </p>
                        <p className="text-white/70 text-sm mt-2">{pred.condition}</p>
                        
                        {/* Confidence Bar */}
                        <div className="mt-3">
                          <div className="flex justify-between text-xs text-white/60 mb-1">
                            <span>Confidence</span>
                            <span>{pred.confidence}%</span>
                          </div>
                          <div className="w-full bg-white/20 rounded-full h-2">
                            <div 
                              className={`rounded-full h-2 transition-all ${
                                pred.confidence >= 80 ? 'bg-green-400' : 
                                pred.confidence >= 60 ? 'bg-yellow-400' : 'bg-red-400'
                              }`}
                              style={{ width: `${pred.confidence}%` }}
                            />
                          </div>
                        </div>

                        <div className="mt-2 text-xs text-white/50">
                          🌧️ {pred.precipitation_probability}% rain
                        </div>
                      </div>
                    ))}
                  </div>
                </div>
              </div>
            )}

            {/* Charts & Analysis Tab */}
            {activeTab === 'charts' && forecast && predictions && (
              <div className="space-y-6">
                {/* Stats Summary */}
                <WeatherStatsCard
                  avgTemp={forecast.forecasts.reduce((sum: number, f: any) => sum + f.temperature.avg, 0) / forecast.forecasts.length}
                  avgHumidity={forecast.forecasts.reduce((sum: number, f: any) => sum + f.humidity, 0) / forecast.forecasts.length}
                  maxTemp={Math.max(...forecast.forecasts.map((f: any) => f.temperature.max))}
                  minTemp={Math.min(...forecast.forecasts.map((f: any) => f.temperature.min))}
                />

                {/* Temperature Chart */}
                <div className="bg-slate-800/50 backdrop-blur-lg rounded-2xl border border-slate-700/50 p-6 shadow-xl">
                  <TemperatureChart forecasts={forecast.forecasts} />
                </div>

                {/* Two Column Charts */}
                <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
                  <div className="bg-slate-800/50 backdrop-blur-lg rounded-2xl border border-slate-700/50 p-6 shadow-xl">
                    <HumidityChart forecasts={forecast.forecasts} />
                  </div>
                  <div className="bg-slate-800/50 backdrop-blur-lg rounded-2xl border border-slate-700/50 p-6 shadow-xl">
                    <PrecipitationChart forecasts={forecast.forecasts} />
                  </div>
                </div>

                {/* AI Predictions Charts */}
                <div className="bg-slate-800/50 backdrop-blur-lg rounded-2xl border border-slate-700/50 p-6 shadow-xl">
                  <PredictionTemperatureChart predictions={predictions.predictions} />
                </div>

                <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
                  <div className="bg-slate-800/50 backdrop-blur-lg rounded-2xl border border-slate-700/50 p-6 shadow-xl">
                    <ConfidenceChart predictions={predictions.predictions} />
                  </div>
                  <div className="bg-slate-800/50 backdrop-blur-lg rounded-2xl border border-slate-700/50 p-6 shadow-xl">
                    <WeatherDistributionChart forecasts={forecast.forecasts} />
                  </div>
                </div>
              </div>
            )}
          </>
        )}

        {/* Feature Cards (shown when no search) */}
        {!weather && !loading && (
          <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
            <div className="bg-slate-800/50 backdrop-blur-lg rounded-2xl border border-slate-700/50 p-8 text-center hover:bg-slate-700 transition-all transform hover:scale-105">
              <div className="text-6xl mb-4">🌡️</div>
              <h3 className="text-2xl font-bold text-white mb-3">Real-Time Weather</h3>
              <p className="text-white/70">Get current weather conditions including temperature, humidity, wind, and more for any city worldwide</p>
            </div>
            
            <div className="bg-slate-800/50 backdrop-blur-lg rounded-2xl border border-slate-700/50 p-8 text-center hover:bg-slate-700 transition-all transform hover:scale-105">
              <div className="text-6xl mb-4">📊</div>
              <h3 className="text-2xl font-bold text-white mb-3">5-Day Forecast</h3>
              <p className="text-white/70">View detailed weather forecasts with 3-hour intervals for the next 5 days</p>
            </div>
            
            <div className="bg-slate-800/50 backdrop-blur-lg rounded-2xl border border-slate-700/50 p-8 text-center hover:bg-slate-700 transition-all transform hover:scale-105">
              <div className="text-6xl mb-4">🤖</div>
              <h3 className="text-2xl font-bold text-white mb-3">AI Predictions</h3>
              <p className="text-white/70">Advanced machine learning models predict weather up to 14 days ahead with confidence scores</p>
            </div>
          </div>
        )}

        {/* Footer */}
        <footer className="mt-12 text-center text-white/50 text-sm">
          <p>AI Weather Forecast Platform - ICT654 Capstone Project</p>
          <p className="mt-1">Built with Next.js, FastAPI & Machine Learning</p>
        </footer>
      </div>
    </main>
  );
}

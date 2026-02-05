'use client';

import {
  Chart as ChartJS,
  CategoryScale,
  LinearScale,
  PointElement,
  LineElement,
  BarElement,
  ArcElement,
  Title,
  Tooltip,
  Legend,
  Filler,
} from 'chart.js';
import { Line, Bar, Doughnut } from 'react-chartjs-2';

// Register Chart.js components
ChartJS.register(
  CategoryScale,
  LinearScale,
  PointElement,
  LineElement,
  BarElement,
  ArcElement,
  Title,
  Tooltip,
  Legend,
  Filler
);

interface ForecastItem {
  date: string;
  day_name: string;
  temperature: {
    avg: number;
    min: number;
    max: number;
  };
  humidity: number;
  weather: {
    main: string;
    description: string;
  };
  pop: number;
  wind: {
    speed: number;
  };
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
  confidence: number;
  precipitation_probability: number;
}

// Temperature Line Chart for Forecast
export function TemperatureChart({ forecasts }: { forecasts: ForecastItem[] }) {
  const labels = forecasts.map((f) => f.day_name);

  const data = {
    labels,
    datasets: [
      {
        label: 'Max Temp (°C)',
        data: forecasts.map((f) => f.temperature.max),
        borderColor: 'rgb(255, 99, 132)',
        backgroundColor: 'rgba(255, 99, 132, 0.2)',
        fill: true,
        tension: 0.4,
      },
      {
        label: 'Min Temp (°C)',
        data: forecasts.map((f) => f.temperature.min),
        borderColor: 'rgb(54, 162, 235)',
        backgroundColor: 'rgba(54, 162, 235, 0.2)',
        fill: true,
        tension: 0.4,
      },
      {
        label: 'Avg Temp (°C)',
        data: forecasts.map((f) => f.temperature.avg),
        borderColor: 'rgb(255, 206, 86)',
        backgroundColor: 'rgba(255, 206, 86, 0.2)',
        fill: false,
        tension: 0.4,
        borderDash: [5, 5],
      },
    ],
  };

  const options = {
    responsive: true,
    maintainAspectRatio: false,
    plugins: {
      legend: {
        position: 'top' as const,
        labels: { color: 'white' },
      },
      title: {
        display: true,
        text: '🌡️ 5-Day Temperature Forecast',
        color: 'white',
        font: { size: 16 },
      },
    },
    scales: {
      x: {
        ticks: { color: 'rgba(255,255,255,0.7)' },
        grid: { color: 'rgba(255,255,255,0.1)' },
      },
      y: {
        ticks: { color: 'rgba(255,255,255,0.7)' },
        grid: { color: 'rgba(255,255,255,0.1)' },
      },
    },
  };

  return (
    <div className="h-80">
      <Line data={data} options={options} />
    </div>
  );
}

// Humidity Bar Chart
export function HumidityChart({ forecasts }: { forecasts: ForecastItem[] }) {
  const labels = forecasts.map((f) => f.day_name);

  const data = {
    labels,
    datasets: [
      {
        label: 'Humidity (%)',
        data: forecasts.map((f) => f.humidity),
        backgroundColor: 'rgba(54, 162, 235, 0.7)',
        borderColor: 'rgb(54, 162, 235)',
        borderWidth: 1,
        borderRadius: 4,
      },
    ],
  };

  const options = {
    responsive: true,
    maintainAspectRatio: false,
    plugins: {
      legend: {
        position: 'top' as const,
        labels: { color: 'white' },
      },
      title: {
        display: true,
        text: '💧 Humidity Levels',
        color: 'white',
        font: { size: 16 },
      },
    },
    scales: {
      x: {
        ticks: { color: 'rgba(255,255,255,0.7)' },
        grid: { color: 'rgba(255,255,255,0.1)' },
      },
      y: {
        min: 0,
        max: 100,
        ticks: { color: 'rgba(255,255,255,0.7)' },
        grid: { color: 'rgba(255,255,255,0.1)' },
      },
    },
  };

  return (
    <div className="h-64">
      <Bar data={data} options={options} />
    </div>
  );
}

// Precipitation Probability Chart
export function PrecipitationChart({ forecasts }: { forecasts: ForecastItem[] }) {
  const labels = forecasts.map((f) => f.day_name);

  const data = {
    labels,
    datasets: [
      {
        label: 'Rain Probability (%)',
        data: forecasts.map((f) => f.pop),
        backgroundColor: 'rgba(75, 192, 192, 0.7)',
        borderColor: 'rgb(75, 192, 192)',
        borderWidth: 1,
        borderRadius: 4,
      },
    ],
  };

  const options = {
    responsive: true,
    maintainAspectRatio: false,
    plugins: {
      legend: {
        position: 'top' as const,
        labels: { color: 'white' },
      },
      title: {
        display: true,
        text: '🌧️ Precipitation Probability',
        color: 'white',
        font: { size: 16 },
      },
    },
    scales: {
      x: {
        ticks: { color: 'rgba(255,255,255,0.7)' },
        grid: { color: 'rgba(255,255,255,0.1)' },
      },
      y: {
        min: 0,
        max: 100,
        ticks: { color: 'rgba(255,255,255,0.7)' },
        grid: { color: 'rgba(255,255,255,0.1)' },
      },
    },
  };

  return (
    <div className="h-64">
      <Bar data={data} options={options} />
    </div>
  );
}

// AI Prediction Temperature Chart
export function PredictionTemperatureChart({ predictions }: { predictions: Prediction[] }) {
  const labels = predictions.map((p) => p.day_name);

  const data = {
    labels,
    datasets: [
      {
        label: 'Predicted High (°C)',
        data: predictions.map((p) => p.temperature.max),
        borderColor: 'rgb(255, 99, 132)',
        backgroundColor: 'rgba(255, 99, 132, 0.2)',
        fill: false,
        tension: 0.3,
      },
      {
        label: 'Predicted (°C)',
        data: predictions.map((p) => p.temperature.predicted),
        borderColor: 'rgb(255, 205, 86)',
        backgroundColor: 'rgba(255, 205, 86, 0.3)',
        fill: true,
        tension: 0.3,
      },
      {
        label: 'Predicted Low (°C)',
        data: predictions.map((p) => p.temperature.min),
        borderColor: 'rgb(54, 162, 235)',
        backgroundColor: 'rgba(54, 162, 235, 0.2)',
        fill: false,
        tension: 0.3,
      },
    ],
  };

  const options = {
    responsive: true,
    maintainAspectRatio: false,
    plugins: {
      legend: {
        position: 'top' as const,
        labels: { color: 'white' },
      },
      title: {
        display: true,
        text: '🤖 AI Temperature Predictions (7 Days)',
        color: 'white',
        font: { size: 16 },
      },
    },
    scales: {
      x: {
        ticks: { color: 'rgba(255,255,255,0.7)' },
        grid: { color: 'rgba(255,255,255,0.1)' },
      },
      y: {
        ticks: { color: 'rgba(255,255,255,0.7)' },
        grid: { color: 'rgba(255,255,255,0.1)' },
      },
    },
  };

  return (
    <div className="h-72">
      <Line data={data} options={options} />
    </div>
  );
}

// AI Confidence Chart
export function ConfidenceChart({ predictions }: { predictions: Prediction[] }) {
  const labels = predictions.map((p) => p.day_name);

  const data = {
    labels,
    datasets: [
      {
        label: 'Confidence (%)',
        data: predictions.map((p) => p.confidence),
        backgroundColor: predictions.map((p) => 
          p.confidence >= 80 ? 'rgba(34, 197, 94, 0.7)' :
          p.confidence >= 60 ? 'rgba(234, 179, 8, 0.7)' :
          'rgba(239, 68, 68, 0.7)'
        ),
        borderColor: predictions.map((p) => 
          p.confidence >= 80 ? 'rgb(34, 197, 94)' :
          p.confidence >= 60 ? 'rgb(234, 179, 8)' :
          'rgb(239, 68, 68)'
        ),
        borderWidth: 1,
        borderRadius: 4,
      },
    ],
  };

  const options = {
    responsive: true,
    maintainAspectRatio: false,
    plugins: {
      legend: {
        display: false,
      },
      title: {
        display: true,
        text: '📊 Prediction Confidence by Day',
        color: 'white',
        font: { size: 16 },
      },
    },
    scales: {
      x: {
        ticks: { color: 'rgba(255,255,255,0.7)' },
        grid: { color: 'rgba(255,255,255,0.1)' },
      },
      y: {
        min: 0,
        max: 100,
        ticks: { color: 'rgba(255,255,255,0.7)' },
        grid: { color: 'rgba(255,255,255,0.1)' },
      },
    },
  };

  return (
    <div className="h-64">
      <Bar data={data} options={options} />
    </div>
  );
}

// Weather Condition Distribution Chart
export function WeatherDistributionChart({ forecasts }: { forecasts: ForecastItem[] }) {
  const conditions = forecasts.reduce((acc: { [key: string]: number }, f) => {
    const condition = f.weather.main;
    acc[condition] = (acc[condition] || 0) + 1;
    return acc;
  }, {});

  const data = {
    labels: Object.keys(conditions),
    datasets: [
      {
        data: Object.values(conditions),
        backgroundColor: [
          'rgba(255, 206, 86, 0.8)',
          'rgba(54, 162, 235, 0.8)',
          'rgba(255, 99, 132, 0.8)',
          'rgba(75, 192, 192, 0.8)',
          'rgba(153, 102, 255, 0.8)',
          'rgba(255, 159, 64, 0.8)',
        ],
        borderColor: [
          'rgb(255, 206, 86)',
          'rgb(54, 162, 235)',
          'rgb(255, 99, 132)',
          'rgb(75, 192, 192)',
          'rgb(153, 102, 255)',
          'rgb(255, 159, 64)',
        ],
        borderWidth: 2,
      },
    ],
  };

  const options = {
    responsive: true,
    maintainAspectRatio: false,
    plugins: {
      legend: {
        position: 'right' as const,
        labels: { color: 'white' },
      },
      title: {
        display: true,
        text: '☁️ Weather Conditions Distribution',
        color: 'white',
        font: { size: 16 },
      },
    },
  };

  return (
    <div className="h-64">
      <Doughnut data={data} options={options} />
    </div>
  );
}

// Combined Stats Summary
export function WeatherStatsCard({ 
  avgTemp, 
  avgHumidity, 
  maxTemp, 
  minTemp 
}: { 
  avgTemp: number; 
  avgHumidity: number; 
  maxTemp: number; 
  minTemp: number; 
}) {
  return (
    <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
      <div className="bg-gradient-to-br from-orange-500/30 to-red-500/30 rounded-xl p-4 text-center border border-white/10">
        <p className="text-white/60 text-sm">Avg Temperature</p>
        <p className="text-3xl font-bold text-white">{avgTemp.toFixed(1)}°C</p>
      </div>
      <div className="bg-gradient-to-br from-red-500/30 to-pink-500/30 rounded-xl p-4 text-center border border-white/10">
        <p className="text-white/60 text-sm">Max Temperature</p>
        <p className="text-3xl font-bold text-white">{maxTemp.toFixed(1)}°C</p>
      </div>
      <div className="bg-gradient-to-br from-blue-500/30 to-cyan-500/30 rounded-xl p-4 text-center border border-white/10">
        <p className="text-white/60 text-sm">Min Temperature</p>
        <p className="text-3xl font-bold text-white">{minTemp.toFixed(1)}°C</p>
      </div>
      <div className="bg-gradient-to-br from-cyan-500/30 to-teal-500/30 rounded-xl p-4 text-center border border-white/10">
        <p className="text-white/60 text-sm">Avg Humidity</p>
        <p className="text-3xl font-bold text-white">{avgHumidity.toFixed(0)}%</p>
      </div>
    </div>
  );
}

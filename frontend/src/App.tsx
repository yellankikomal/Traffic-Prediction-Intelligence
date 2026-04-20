import React, { useState, useEffect } from 'react';
import Map, { Marker, NavigationControl, FullscreenControl } from 'react-map-gl/mapbox';
import 'mapbox-gl/dist/mapbox-gl.css';
import axios from 'axios';

// Mapbox Token (Provide via .env or directly)
const MAPBOX_TOKEN = import.meta.env.VITE_MAPBOX_TOKEN || "pk.eyJ1IjoibW9ja3VzZXIiLCJhIjoiY2x0bW9jazEyMzQ1NiJ9.mockTokenForDemo";

export default function App() {
  const [dashboardData, setDashboardData] = useState({ live_traffic: [], predictions: [] });
  const [selectedLocation, setSelectedLocation] = useState(null);

  useEffect(() => {
    // Fetch initial mock data
    axios.get('http://localhost:8000/dashboard')
      .then(res => setDashboardData(res.data))
      .catch(err => console.error("Failed to load dashboard data", err));
  }, []);

  return (
    <div className="flex flex-col h-screen bg-slate-900 text-slate-100 font-sans">
      <header className="px-6 py-4 border-b border-slate-700 bg-slate-800 shadow-md">
        <h1 className="text-2xl font-bold bg-clip-text text-transparent bg-gradient-to-r from-blue-400 to-emerald-400">
          Predictive Traffic Intelligence
        </h1>
        <p className="text-sm text-slate-400 mt-1">Multi-Source Fusion using YOLOv8 & LSTM</p>
      </header>

      <div className="flex flex-1 overflow-hidden">
        {/* Sidebar */}
        <aside className="w-80 bg-slate-800 border-r border-slate-700 p-4 flex flex-col gap-6 overflow-y-auto">
          <div>
            <h2 className="text-lg font-semibold mb-3 border-b border-slate-700 pb-2">Live Insights</h2>
            {dashboardData.live_traffic.map((t, i) => (
              <div key={i} className="bg-slate-700 rounded p-3 mb-3 cursor-pointer hover:bg-slate-600 transition" onClick={() => setSelectedLocation(t)}>
                <div className="flex justify-between items-center mb-1">
                  <span className="font-medium text-blue-300">Loc: {t.location}</span>
                  <span className={`text-xs px-2 py-1 rounded ${t.congestion_level === 'Severe' ? 'bg-red-900 text-red-200' : 'bg-green-900 text-green-200'}`}>
                    {t.congestion_level}
                  </span>
                </div>
                <div className="text-sm text-slate-300">
                  <p>Vehicles: {t.vehicle_count}</p>
                  <p>Density: {t.density}</p>
                  <p>Anomaly: <span className={t.anomaly !== 'None' ? 'text-amber-400' : ''}>{t.anomaly}</span></p>
                </div>
              </div>
            ))}
          </div>

          <div>
            <h2 className="text-lg font-semibold mb-3 border-b border-slate-700 pb-2">Predictions (30m)</h2>
            {dashboardData.predictions.map((p, i) => (
              <div key={i} className="bg-slate-700 rounded p-3 mb-3 border-l-4 border-indigo-500">
                <div className="flex justify-between items-center mb-1">
                  <span className="font-medium text-indigo-300">Loc: {p.location}</span>
                  <span className="text-xs font-bold text-slate-200">{p.predicted_congestion}</span>
                </div>
                <div className="text-sm text-slate-300">
                  <p>Confidence: {(p.confidence * 100).toFixed(1)}%</p>
                </div>
              </div>
            ))}
          </div>
        </aside>

        {/* Map View */}
        <main className="flex-1 relative">
          <Map
            initialViewState={{
              longitude: -74.0060,
              latitude: 40.7128,
              zoom: 12
            }}
            mapStyle="mapbox://styles/mapbox/dark-v11"
            mapboxAccessToken={MAPBOX_TOKEN}
          >
            <FullscreenControl position="top-right" />
            <NavigationControl position="top-right" />

            {/* Markers for Live Traffic */}
            {dashboardData.live_traffic.map((t, i) => {
              const [lat, lng] = t.location.split(',').map(Number);
              return (
                <Marker key={`live-${i}`} longitude={lng} latitude={lat} color="red" onClick={() => setSelectedLocation(t)} />
              );
            })}
          </Map>

          {/* Overlay Info Panel */}
          {selectedLocation && (
            <div className="absolute top-4 right-14 w-72 bg-slate-800/95 backdrop-blur rounded-lg border border-slate-600 shadow-xl p-4">
              <div className="flex justify-between items-start mb-2">
                <h3 className="font-semibold text-lg">CCTV Snapshot</h3>
                <button className="text-slate-400 hover:text-white" onClick={() => setSelectedLocation(null)}>✕</button>
              </div>
              <div className="w-full h-32 bg-slate-900 rounded mb-3 flex items-center justify-center border border-slate-700 relative overflow-hidden">
                <div className="absolute inset-0 bg-blue-500/10 mix-blend-overlay"></div>
                <span className="text-sm text-slate-500 z-10">[CCTV Feed Simulation]</span>
              </div>
              <div className="text-sm text-slate-200 space-y-1">
                <p>Location: <span className="font-mono text-xs">{selectedLocation.location}</span></p>
                <p>Count: <span className="font-bold text-white">{selectedLocation.vehicle_count}</span></p>
                <p>Status: <span className="text-red-400 font-semibold">{selectedLocation.congestion_level}</span></p>
              </div>
            </div>
          )}
        </main>
      </div>
    </div>
  );
}

import React, { useEffect, useMemo, useState } from 'react';
import { AlertCircle } from 'lucide-react';
import { MapContainer, TileLayer, Marker, Popup, Circle } from 'react-leaflet';
import 'leaflet/dist/leaflet.css';
import L from 'leaflet';
import { trafficAPI, TrafficLight } from '@/lib/api';

const DefaultIcon = new L.Icon({
  iconUrl: 'https://unpkg.com/leaflet@1.9.4/dist/images/marker-icon.png',
  shadowUrl: 'https://unpkg.com/leaflet@1.9.4/dist/images/marker-shadow.png',
  iconSize: [25, 41],
  iconAnchor: [12, 41],
});
L.Marker.prototype.options.icon = DefaultIcon;

export const TrafficMap = () => {
  const [lights, setLights] = useState<TrafficLight[]>([]);

  useEffect(() => {
    let mounted = true;
    const load = async () => {
      const data = await trafficAPI.getTrafficLights();
      if (mounted) setLights(data);
    };
    load();
    const id = setInterval(load, 5000);
    return () => {
      mounted = false;
      clearInterval(id);
    };
  }, []);

  const center = useMemo<[number, number]>(() => [12.9716, 77.5946], []);

  const getPhaseColor = (phase: TrafficLight['current_phase']) => {
    if (phase === 'red') return '#ef4444';
    if (phase === 'yellow') return '#f59e0b';
    return '#22c55e';
  };

  return (
    <div className="glass-panel p-6 h-full">
      <div className="flex items-center justify-between mb-4">
        <h2 className="text-lg font-semibold text-foreground">Traffic Map</h2>
        <div className="flex items-center space-x-2"></div>
      </div>

      <div className="relative rounded-xl overflow-hidden border border-glass-border" style={{ height: 320 }}>
        <MapContainer center={[20.2961, 85.8245]} zoom={12} style={{ height: '100%', width: '100%' }}>
          <TileLayer
            attribution='&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors'
            url="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png"
          />
          {lights.map((l) => (
            <Marker position={[l.coordinates.lat, l.coordinates.lng]} key={l.id}>
              <Popup>
                <div className="space-y-1">
                  <div className="text-sm font-medium">{l.intersection_id}</div>
                  <div className="text-xs">Phase: <span className="capitalize">{l.current_phase}</span></div>
                  <div className="text-xs">Next in: {l.next_phase_in}s</div>
                </div>
              </Popup>
            </Marker>
          ))}
          {lights.map((l) => (
            <Circle
              key={`${l.id}-c`}
              center={[l.coordinates.lat, l.coordinates.lng]}
              radius={200}
              pathOptions={{ color: getPhaseColor(l.current_phase), fillColor: getPhaseColor(l.current_phase), fillOpacity: 0.15 }}
            />
          ))}
        </MapContainer>
      </div>
    </div>
  );
};
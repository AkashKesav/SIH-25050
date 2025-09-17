import axios from 'axios';

const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000';

const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

export interface TrafficData {
  intersection_id: string;
  vehicle_count: number;
  average_speed: number;
  congestion_level: 'low' | 'medium' | 'high';
  timestamp: string;
}

export interface TrafficLight {
  id: string;
  intersection_id: string;
  current_phase: 'red' | 'yellow' | 'green';
  phase_duration: number;
  next_phase_in: number;
  coordinates: { lat: number; lng: number };
}

export interface CameraFeed {
  id: string;
  location: string;
  status: 'online' | 'offline' | 'maintenance';
  last_update: string;
  stream_url?: string;
}

export interface AnalyticsData {
  average_commute_time: number;
  congestion_reduction: number;
  vehicles_processed: number;
  system_efficiency: number;
  active_incidents: number;
}

// Simple random helpers for mocks
const randomInt = (min: number, max: number) => Math.floor(Math.random() * (max - min + 1)) + min;
const randomChoice = <T,>(arr: T[]): T => arr[Math.floor(Math.random() * arr.length)];
const sleep = (ms: number) => new Promise((res) => setTimeout(res, ms));

export const trafficAPI = {
  // Get real-time traffic data (mock)
  getTrafficData: async (): Promise<TrafficData[]> => {
    await sleep(300);
    const intersections = ['INT001', 'INT002', 'INT003', 'INT004', 'INT005'];
    return intersections.map((id) => ({
      intersection_id: id,
      vehicle_count: randomInt(10, 120),
      average_speed: randomInt(10, 60),
      congestion_level: randomChoice(['low', 'medium', 'high']),
      timestamp: new Date().toISOString(),
    }));
  },

  // Get traffic light status (mock)
  getTrafficLights: async (): Promise<TrafficLight[]> => {
    await sleep(300);
    const base: Array<Omit<TrafficLight, 'phase_duration' | 'next_phase_in' | 'current_phase'>> = [
      { id: 'TL-1', intersection_id: 'INT001', coordinates: { lat: 20.2961, lng: 85.8245 } }, // Bhubaneswar center
      { id: 'TL-2', intersection_id: 'INT002', coordinates: { lat: 20.3015, lng: 85.8193 } }, // Master Canteen area
      { id: 'TL-3', intersection_id: 'INT003', coordinates: { lat: 20.2826, lng: 85.8420 } }, // Khandagiri
      { id: 'TL-4', intersection_id: 'INT004', coordinates: { lat: 20.3122, lng: 85.8236 } }, // Chandrasekharpur
    ];
    return base.map((b) => ({
      ...b,
      current_phase: randomChoice(['red', 'yellow', 'green']),
      phase_duration: randomInt(20, 90),
      next_phase_in: randomInt(3, 30),
    }));
  },

  // Update traffic light timing (mock no-op)
  updateTrafficLight: async (_lightId: string, _phase_duration: number): Promise<void> => {
    await sleep(200);
    return;
  },

  // Get camera feeds (mock with real traffic camera streams)
  getCameraFeeds: async (): Promise<CameraFeed[]> => {
    await sleep(250);
    const streams = [
      // User-provided streams (converted to embed URLs)
      'https://www.youtube.com/embed/DgJlC8WemnE?autoplay=1&mute=1&controls=0&showinfo=0&rel=0',
      'https://www.youtube.com/embed/DgJlC8WemnE?autoplay=1&mute=1&controls=0&showinfo=0&rel=0',
      'https://www.youtube.com/embed/C8ZnS8zhXsE?autoplay=1&mute=1&controls=0&showinfo=0&rel=0',
      'https://www.youtube.com/embed/KJ3wXzEL2GM?autoplay=1&mute=1&controls=0&showinfo=0&rel=0',
    ];
    const locations = [
      'Master Canteen, Bhubaneswar',
      'Khandagiri, Bhubaneswar', 
      'Chandrasekharpur, Bhubaneswar',
      'Janpath, Bhubaneswar',
      'Cuttack Junction',
      'Puri Beach Road'
    ];
    const now = new Date().toISOString();
    const build = (i: number): CameraFeed => ({
      id: `CAM-${i + 1}`,
      location: locations[i % locations.length],
      status: randomChoice(['online', 'online', 'maintenance']),
      last_update: now,
      stream_url: streams[i % streams.length],
    });
    return [build(0), build(1), build(2), build(3)];
  },

  // Get analytics (mock)
  getAnalytics: async (): Promise<AnalyticsData> => {
    await sleep(200);
    return {
      average_commute_time: Number((20 + Math.random() * 10).toFixed(1)),
      congestion_reduction: Number((5 + Math.random() * 15).toFixed(1)),
      vehicles_processed: randomInt(20000, 35000),
      system_efficiency: Number((85 + Math.random() * 10).toFixed(1)),
      active_incidents: randomInt(0, 8),
    };
  },

  // Get traffic predictions (mock static)
  getPredictions: async (intersection_id: string): Promise<{
    intersection_id: string;
    current_time: string;
    predictions: Array<{
      hour: string;
      predicted_vehicles: number;
      predicted_speed: number;
      congestion_level: 'low' | 'medium' | 'high';
    }>;
    accuracy: number;
  }> => {
    await sleep(300);
    const hours = Array.from({ length: 8 }).map((_, i) => `${(new Date().getHours() + i) % 24}:00`);
    return {
      intersection_id,
      current_time: new Date().toISOString(),
      predictions: hours.map((h) => ({
        hour: h,
        predicted_vehicles: randomInt(20, 120),
        predicted_speed: randomInt(10, 60),
        congestion_level: randomChoice(['low', 'medium', 'high']),
      })),
      accuracy: Number((70 + Math.random() * 20).toFixed(1)),
    };
  },

  // Upload camera image for analysis (mock echo minimal)
  analyzeTrafficImage: async (_imageData: string, _intersection_id: string): Promise<TrafficData> => {
    await sleep(400);
    return {
      intersection_id: _intersection_id,
      vehicle_count: randomInt(10, 100),
      average_speed: randomInt(15, 55),
      congestion_level: randomChoice(['low', 'medium', 'high']),
      timestamp: new Date().toISOString(),
    };
  },
};

export default api;
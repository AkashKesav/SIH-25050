import React, { useState, useEffect } from 'react';
import { Clock, MapPin, Settings2, Zap, AlertTriangle } from 'lucide-react';
import { Button } from '@/components/ui/button';
import { trafficAPI, TrafficLight } from '@/lib/api';

interface TrafficLightProps {
  id: string;
  intersection: string;
  currentLight: 'red' | 'yellow' | 'green';
  timeRemaining: number;
  coordinates: { lat: number; lng: number };
  phaseDuration: number;
  onOptimize?: (id: string, duration: number) => void;
  onLightChange?: (id: string, newPhase: 'red' | 'yellow' | 'green') => void;
}

export const TrafficLightControl = ({ 
  id, 
  intersection, 
  currentLight, 
  timeRemaining, 
  coordinates, 
  phaseDuration,
  onOptimize,
  onLightChange
}: TrafficLightProps) => {
  const [isManualMode, setIsManualMode] = useState(false);
  const [optimizedDuration, setOptimizedDuration] = useState(phaseDuration);
  const [isOptimizing, setIsOptimizing] = useState(false);
  const [localCurrentLight, setLocalCurrentLight] = useState(currentLight);
  const [localTimeRemaining, setLocalTimeRemaining] = useState(timeRemaining);

  // Update local state when props change
  useEffect(() => {
    setLocalCurrentLight(currentLight);
    setLocalTimeRemaining(timeRemaining);
  }, [currentLight, timeRemaining]);

  // Countdown timer
  useEffect(() => {
    if (!isManualMode && localTimeRemaining > 0) {
      const timer = setTimeout(() => {
        setLocalTimeRemaining(prev => Math.max(0, prev - 1));
      }, 1000);
      return () => clearTimeout(timer);
    }
  }, [localTimeRemaining, isManualMode]);

  const handleLightChange = (newPhase: 'red' | 'yellow' | 'green') => {
    setLocalCurrentLight(newPhase);
    setLocalTimeRemaining(optimizedDuration);
    onLightChange?.(id, newPhase);
  };
  
  return (
    <div className="glass-panel p-4">
      <div className="flex items-center justify-between mb-4">
        <div>
          <h3 className="text-sm font-medium text-foreground">{intersection}</h3>
          <div className="flex items-center space-x-1 text-xs text-muted-foreground">
            <MapPin className="w-3 h-3" />
            <span>{coordinates.lat.toFixed(4)}°N, {coordinates.lng.toFixed(4)}°E</span>
          </div>
        </div>
        
        <div className="flex items-center space-x-2">
          <Button
            variant="ghost"
            size="sm"
            onClick={() => setIsManualMode(!isManualMode)}
            className={`text-xs ${isManualMode ? 'bg-primary/20 text-primary' : ''}`}
          >
            <Settings2 className="w-3 h-3 mr-1" />
            {isManualMode ? 'Manual' : 'Auto'}
          </Button>
          
          <Button
            variant="ghost"
            size="sm"
            onClick={() => onOptimize && onOptimize(id, optimizedDuration)}
            disabled={isOptimizing}
            className="text-xs text-green-600 hover:bg-green-50"
          >
            <Zap className="w-3 h-3 mr-1" />
            {isOptimizing ? '...' : 'AI Optimize'}
          </Button>
        </div>
      </div>
      
      {/* Traffic Light Visualization */}
      <div className="flex items-center justify-center mb-4">
        <div className="bg-muted/20 rounded-lg p-3 border border-glass-border">
          <div className="flex flex-col space-y-2">
            <div className={`traffic-light ${localCurrentLight === 'red' ? 'active bg-traffic-red' : 'bg-muted/50'}`}></div>
            <div className={`traffic-light ${localCurrentLight === 'yellow' ? 'active bg-traffic-yellow' : 'bg-muted/50'}`}></div>
            <div className={`traffic-light ${localCurrentLight === 'green' ? 'active bg-traffic-green' : 'bg-muted/50'}`}></div>
          </div>
        </div>
      </div>
      
      {/* Current Status */}
      <div className="space-y-2">
        <div className="flex items-center justify-between">
          <span className="text-xs text-muted-foreground">Current Light:</span>
          <span className={`text-xs font-medium capitalize ${
            localCurrentLight === 'red' ? 'text-traffic-red' :
            localCurrentLight === 'yellow' ? 'text-traffic-yellow' :
            'text-traffic-green'
          }`}>
            {localCurrentLight}
          </span>
        </div>
        
        <div className="flex items-center justify-between">
          <span className="text-xs text-muted-foreground">Time Remaining:</span>
          <div className="flex items-center space-x-1">
            <Clock className="w-3 h-3 text-muted-foreground" />
            <span className="text-xs font-medium text-foreground">{localTimeRemaining}s</span>
          </div>
        </div>
        
        <div className="flex items-center justify-between">
          <span className="text-xs text-muted-foreground">Phase Duration:</span>
          <span className="text-xs font-medium text-foreground">{optimizedDuration}s</span>
        </div>
        
        <div className="w-full bg-muted/30 rounded-full h-1.5 mt-2">
          <div 
            className={`h-1.5 rounded-full transition-all duration-1000 ${
              localCurrentLight === 'red' ? 'bg-traffic-red' :
              localCurrentLight === 'yellow' ? 'bg-traffic-yellow' :
              'bg-traffic-green'
            }`}
            style={{ width: `${(localTimeRemaining / optimizedDuration) * 100}%` }}
          ></div>
        </div>
      </div>
      
      {/* Manual Controls */}
      {isManualMode && (
        <div className="mt-4 pt-4 border-t border-glass-border">
          <div className="grid grid-cols-3 gap-2">
            <Button 
              variant="outline" 
              size="sm" 
              onClick={() => handleLightChange('red')}
              className={`text-xs border-traffic-red/30 hover:bg-traffic-red/10 ${
                localCurrentLight === 'red' ? 'bg-traffic-red/20 border-traffic-red' : ''
              }`}
            >
              Red
            </Button>
            <Button 
              variant="outline" 
              size="sm" 
              onClick={() => handleLightChange('yellow')}
              className={`text-xs border-traffic-yellow/30 hover:bg-traffic-yellow/10 ${
                localCurrentLight === 'yellow' ? 'bg-traffic-yellow/20 border-traffic-yellow' : ''
              }`}
            >
              Yellow
            </Button>
            <Button 
              variant="outline" 
              size="sm" 
              onClick={() => handleLightChange('green')}
              className={`text-xs border-traffic-green/30 hover:bg-traffic-green/10 ${
                localCurrentLight === 'green' ? 'bg-traffic-green/20 border-traffic-green' : ''
              }`}
            >
              Green
            </Button>
          </div>
        </div>
      )}
    </div>
  );
};

export const TrafficLightsGrid = () => {
  const [trafficLights, setTrafficLights] = useState<TrafficLight[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    fetchTrafficLights();
    const interval = setInterval(fetchTrafficLights, 5000); // Update every 5 seconds
    return () => clearInterval(interval);
  }, []);

  const fetchTrafficLights = async () => {
    try {
      const data = await trafficAPI.getTrafficLights();
      setTrafficLights(data);
      setLoading(false);
    } catch (err) {
      setError('Failed to fetch traffic lights');
      setLoading(false);
    }
  };

  const handleOptimize = async (lightId: string, duration: number) => {
    try {
      await trafficAPI.updateTrafficLight(lightId, duration);
      fetchTrafficLights(); // Refresh data
    } catch (err) {
      console.error('Failed to optimize traffic light:', err);
    }
  };

  const handleLightChange = (lightId: string, newPhase: 'red' | 'yellow' | 'green') => {
    setTrafficLights(prevLights => 
      prevLights.map(light => 
        light.id === lightId 
          ? { ...light, current_phase: newPhase, next_phase_in: light.phase_duration }
          : light
      )
    );
  };

  if (loading) {
    return (
      <div className="flex items-center justify-center h-48">
        <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-primary"></div>
      </div>
    );
  }

  if (error) {
    return (
      <div className="glass-panel p-6">
        <div className="flex items-center space-x-2 text-danger">
          <AlertTriangle className="w-4 h-4" />
          <span className="text-sm">{error}</span>
        </div>
      </div>
    );
  }

  return (
    <div className="space-y-4">
      {trafficLights.map((light) => (
        <TrafficLightControl
          key={light.id}
          id={light.id}
          intersection={light.intersection_id}
          currentLight={light.current_phase as 'red' | 'yellow' | 'green'}
          timeRemaining={light.next_phase_in}
          coordinates={light.coordinates}
          phaseDuration={light.phase_duration}
          onOptimize={handleOptimize}
          onLightChange={handleLightChange}
        />
      ))}
    </div>
  );
};
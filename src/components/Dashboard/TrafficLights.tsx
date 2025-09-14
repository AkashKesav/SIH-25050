import React, { useState } from 'react';
import { Clock, MapPin, Settings2 } from 'lucide-react';
import { Button } from '@/components/ui/button';

interface TrafficLightProps {
  intersection: string;
  currentLight: 'red' | 'yellow' | 'green';
  timeRemaining: number;
  coordinates: string;
}

export const TrafficLightControl = ({ intersection, currentLight, timeRemaining, coordinates }: TrafficLightProps) => {
  const [isManualMode, setIsManualMode] = useState(false);
  
  return (
    <div className="glass-panel p-4">
      <div className="flex items-center justify-between mb-4">
        <div>
          <h3 className="text-sm font-medium text-foreground">{intersection}</h3>
          <div className="flex items-center space-x-1 text-xs text-muted-foreground">
            <MapPin className="w-3 h-3" />
            <span>{coordinates}</span>
          </div>
        </div>
        
        <Button
          variant="ghost"
          size="sm"
          onClick={() => setIsManualMode(!isManualMode)}
          className={`text-xs ${isManualMode ? 'bg-primary/20 text-primary' : ''}`}
        >
          <Settings2 className="w-3 h-3 mr-1" />
          {isManualMode ? 'Manual' : 'Auto'}
        </Button>
      </div>
      
      {/* Traffic Light Visualization */}
      <div className="flex items-center justify-center mb-4">
        <div className="bg-muted/20 rounded-lg p-3 border border-glass-border">
          <div className="flex flex-col space-y-2">
            <div className={`traffic-light ${currentLight === 'red' ? 'active bg-traffic-red' : 'bg-muted/50'}`}></div>
            <div className={`traffic-light ${currentLight === 'yellow' ? 'active bg-traffic-yellow' : 'bg-muted/50'}`}></div>
            <div className={`traffic-light ${currentLight === 'green' ? 'active bg-traffic-green' : 'bg-muted/50'}`}></div>
          </div>
        </div>
      </div>
      
      {/* Current Status */}
      <div className="space-y-2">
        <div className="flex items-center justify-between">
          <span className="text-xs text-muted-foreground">Current Light:</span>
          <span className={`text-xs font-medium capitalize ${
            currentLight === 'red' ? 'text-traffic-red' :
            currentLight === 'yellow' ? 'text-traffic-yellow' :
            'text-traffic-green'
          }`}>
            {currentLight}
          </span>
        </div>
        
        <div className="flex items-center justify-between">
          <span className="text-xs text-muted-foreground">Time Remaining:</span>
          <div className="flex items-center space-x-1">
            <Clock className="w-3 h-3 text-muted-foreground" />
            <span className="text-xs font-medium text-foreground">{timeRemaining}s</span>
          </div>
        </div>
        
        <div className="w-full bg-muted/30 rounded-full h-1.5 mt-2">
          <div 
            className={`h-1.5 rounded-full transition-all duration-1000 ${
              currentLight === 'red' ? 'bg-traffic-red' :
              currentLight === 'yellow' ? 'bg-traffic-yellow' :
              'bg-traffic-green'
            }`}
            style={{ width: `${(timeRemaining / 120) * 100}%` }}
          ></div>
        </div>
      </div>
      
      {/* Manual Controls */}
      {isManualMode && (
        <div className="mt-4 pt-4 border-t border-glass-border">
          <div className="grid grid-cols-3 gap-2">
            <Button variant="outline" size="sm" className="text-xs border-traffic-red/30 hover:bg-traffic-red/10">
              Red
            </Button>
            <Button variant="outline" size="sm" className="text-xs border-traffic-yellow/30 hover:bg-traffic-yellow/10">
              Yellow
            </Button>
            <Button variant="outline" size="sm" className="text-xs border-traffic-green/30 hover:bg-traffic-green/10">
              Green
            </Button>
          </div>
        </div>
      )}
    </div>
  );
};

export const TrafficLightsGrid = () => {
  const trafficLights = [
    { intersection: "MG Road & Brigade Rd", currentLight: "green" as const, timeRemaining: 45, coordinates: "12.9716°N, 77.5946°E" },
    { intersection: "Whitefield Main Rd", currentLight: "red" as const, timeRemaining: 78, coordinates: "12.9698°N, 77.7500°E" },
    { intersection: "Koramangala Junction", currentLight: "yellow" as const, timeRemaining: 15, coordinates: "12.9279°N, 77.6271°E" },
    { intersection: "Electronic City", currentLight: "green" as const, timeRemaining: 32, coordinates: "12.8456°N, 77.6603°E" },
  ];

  return (
    <div className="space-y-4">
      {trafficLights.map((light, index) => (
        <TrafficLightControl key={index} {...light} />
      ))}
    </div>
  );
};
import React from 'react';
import { MapPin, Zap, AlertCircle } from 'lucide-react';

export const TrafficMap = () => {
  return (
    <div className="glass-panel p-6 h-full">
      <div className="flex items-center justify-between mb-4">
        <h2 className="text-lg font-semibold text-foreground">Traffic Heat Map</h2>
        <div className="flex items-center space-x-2">
          <div className="flex items-center space-x-1 px-2 py-1 rounded-md bg-danger/20">
            <AlertCircle className="w-3 h-3 text-danger" />
            <span className="text-xs text-danger font-medium">High Congestion</span>
          </div>
        </div>
      </div>
      
      <div className="relative rounded-xl overflow-hidden bg-gradient-glass border border-glass-border">
        <img 
          src="/assets/traffic-heatmap.png" 
          alt="Traffic Heat Map showing congestion levels across the city"
          className="w-full h-64 object-cover"
        />
        
        {/* Overlay Controls */}
        <div className="absolute top-4 right-4 flex flex-col space-y-2">
          <button className="w-8 h-8 rounded-lg bg-card-glass backdrop-blur-sm border border-glass-border flex items-center justify-center hover:bg-glass-hover transition-smooth">
            <Zap className="w-4 h-4 text-primary" />
          </button>
          <button className="w-8 h-8 rounded-lg bg-card-glass backdrop-blur-sm border border-glass-border flex items-center justify-center hover:bg-glass-hover transition-smooth">
            <MapPin className="w-4 h-4 text-foreground" />
          </button>
        </div>
        
        {/* Legend */}
        <div className="absolute bottom-4 left-4">
          <div className="flex items-center space-x-4 p-2 rounded-lg bg-card-glass backdrop-blur-sm border border-glass-border">
            <div className="flex items-center space-x-2">
              <div className="w-3 h-3 rounded-full bg-success"></div>
              <span className="text-xs text-foreground">Low</span>
            </div>
            <div className="flex items-center space-x-2">
              <div className="w-3 h-3 rounded-full bg-warning"></div>
              <span className="text-xs text-foreground">Medium</span>
            </div>
            <div className="flex items-center space-x-2">
              <div className="w-3 h-3 rounded-full bg-danger"></div>
              <span className="text-xs text-foreground">High</span>
            </div>
          </div>
        </div>
      </div>
      
      <div className="mt-4 grid grid-cols-3 gap-4">
        <div className="text-center">
          <div className="text-sm font-medium text-success">23%</div>
          <div className="text-xs text-muted-foreground">Low Traffic</div>
        </div>
        <div className="text-center">
          <div className="text-sm font-medium text-warning">45%</div>
          <div className="text-xs text-muted-foreground">Medium Traffic</div>
        </div>
        <div className="text-center">
          <div className="text-sm font-medium text-danger">32%</div>
          <div className="text-xs text-muted-foreground">High Traffic</div>
        </div>
      </div>
    </div>
  );
};
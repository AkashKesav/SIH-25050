import React from 'react';
import { Camera, Maximize2, RotateCw } from 'lucide-react';

interface CameraFeedProps {
  title: string;
  location: string;
  status?: 'online' | 'offline' | 'maintenance';
  stream_url?: string;
}

export const CameraFeed = ({ title, location, status = 'online', stream_url }: CameraFeedProps) => {
  const getStatusColor = () => {
    switch (status) {
      case 'online':
        return 'bg-success';
      case 'offline':
        return 'bg-danger';
      case 'maintenance':
        return 'bg-warning';
      default:
        return 'bg-muted';
    }
  };

  return (
    <div className="glass-panel p-4">
      <div className="flex items-center justify-between mb-3">
        <div className="flex items-center space-x-2">
          <Camera className="w-4 h-4 text-primary" />
          <div>
            <h3 className="text-sm font-medium text-foreground">{title}</h3>
            <p className="text-xs text-muted-foreground">{location}</p>
          </div>
        </div>
        
        <div className="flex items-center space-x-2">
          <div className={`w-2 h-2 rounded-full ${getStatusColor()}`}></div>
          <span className="text-xs text-muted-foreground capitalize">{status}</span>
        </div>
      </div>
      
      <div className="relative rounded-lg overflow-hidden bg-gradient-glass border border-glass-border">
        {status === 'online' && stream_url ? (
          <iframe
            src={stream_url}
            title={title}
            allow="autoplay; encrypted-media"
            className="w-full h-32"
          />
        ) : (
          <img 
            src="/assets/traffic-camera.png" 
            alt={`Traffic camera feed from ${location}`}
            className="w-full h-32 object-cover"
          />
        )}
        
        {/* Camera Controls Overlay */}
        <div className="absolute inset-0 bg-black/20 opacity-0 hover:opacity-100 transition-smooth flex items-center justify-center">
          <div className="flex space-x-2">
            <button className="w-8 h-8 rounded-lg bg-card-glass backdrop-blur-sm border border-glass-border flex items-center justify-center hover:bg-glass-hover transition-smooth">
              <Maximize2 className="w-3 h-3 text-foreground" />
            </button>
            <button className="w-8 h-8 rounded-lg bg-card-glass backdrop-blur-sm border border-glass-border flex items-center justify-center hover:bg-glass-hover transition-smooth">
              <RotateCw className="w-3 h-3 text-foreground" />
            </button>
          </div>
        </div>
        
        {/* Live indicator */}
        <div className="absolute top-2 left-2 flex items-center space-x-1 px-2 py-1 rounded-md bg-danger/90 backdrop-blur-sm">
          <div className="w-2 h-2 rounded-full bg-white animate-pulse"></div>
          <span className="text-xs text-white font-medium">LIVE</span>
        </div>
      </div>
    </div>
  );
};
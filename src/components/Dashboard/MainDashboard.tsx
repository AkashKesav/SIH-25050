import React from 'react';
import { Car, Clock, MapPin, TrendingUp, AlertTriangle, CheckCircle } from 'lucide-react';
import { DashboardHeader } from './Header';
import { StatCard } from './StatCard';
import { TrafficMap } from './TrafficMap';
import { CameraFeed } from './CameraFeed';
import { TrafficLightsGrid } from './TrafficLights';
import { trafficAPI, CameraFeed as CameraFeedType } from '@/lib/api';

export const MainDashboard = () => {
  const [cameraFeeds, setCameraFeeds] = React.useState<CameraFeedType[]>([]);

  React.useEffect(() => {
    trafficAPI.getCameraFeeds().then(setCameraFeeds).catch(() => setCameraFeeds([]));
  }, []);

  const stats = [
    {
      title: "Average Commute Time",
      value: "23.4 min",
      change: "-8.2%",
      changeType: "positive" as const,
      icon: Clock,
      description: "City-wide average"
    },
    {
      title: "Active Intersections",
      value: "142",
      change: "+3",
      changeType: "positive" as const,
      icon: MapPin,
      description: "All systems operational"
    },
    {
      title: "Traffic Incidents",
      value: "7",
      change: "+2",
      changeType: "negative" as const,
      icon: AlertTriangle,
      description: "2 minor, 1 moderate alert"
    },
    {
      title: "Congestion Level",
      value: "Medium",
      change: "-15%",
      changeType: "positive" as const,
      icon: TrendingUp,
      description: "Peak hours: 8-10 AM, 6-8 PM"
    },
    {
      title: "Vehicles Processed",
      value: "28.5k",
      change: "+1.2k",
      changeType: "positive" as const,
      icon: Car,
      description: "Last 24 hours"
    },
    {
      title: "System Efficiency",
      value: "94.2%",
      change: "+2.1%",
      changeType: "positive" as const,
      icon: CheckCircle,
      description: "Normal operations"
    }
  ];

  return (
    <div className="min-h-screen p-6 space-y-6">
      <DashboardHeader />
      
      {/* Statistics Grid */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
        {stats.map((stat, index) => (
          <StatCard key={index} {...stat} />
        ))}
      </div>
      
      {/* Main Content - Heat Map */}
      <div className="w-full">
        <TrafficMap />
      </div>
      
      {/* Camera Feeds */}
      <div className="glass-panel p-6">
        <h2 className="text-lg font-semibold text-foreground mb-4">Live Camera Feeds</h2>
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
          {cameraFeeds.map((feed) => (
            <CameraFeed key={feed.id} title={feed.id} location={feed.location} status={feed.status} stream_url={feed.stream_url} />
          ))}
        </div>
      </div>
      
      {/* Traffic Light Controls */}
      <div className="glass-panel p-4">
        <h2 className="text-lg font-semibold text-foreground mb-4">Traffic Light Controls</h2>
        <TrafficLightsGrid />
      </div>

    </div>
  );
};
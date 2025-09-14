import React from 'react';
import { Car, Clock, MapPin, TrendingUp, Users, Zap, AlertTriangle, CheckCircle } from 'lucide-react';
import { DashboardHeader } from './Header';
import { StatCard } from './StatCard';
import { TrafficMap } from './TrafficMap';
import { CameraFeed } from './CameraFeed';
import { TrafficLightsGrid } from './TrafficLights';

export const MainDashboard = () => {
  const stats = [
    {
      title: "Average Commute Time",
      value: "23.4 min",
      change: "-8.2%",
      changeType: "positive" as const,
      icon: Clock,
      description: "10% reduction from AI optimization"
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
      description: "AI optimization active"
    }
  ];

  const cameraFeeds = [
    { title: "Camera 1", location: "MG Road Junction", status: "online" as const },
    { title: "Camera 2", location: "Brigade Road Cross", status: "online" as const },
    { title: "Camera 3", location: "Whitefield Main", status: "maintenance" as const },
    { title: "Camera 4", location: "Electronic City", status: "online" as const },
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
      
      {/* Main Content Grid */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Traffic Map - Takes up 2/3 of the width */}
        <div className="lg:col-span-2">
          <TrafficMap />
        </div>
        
        {/* Traffic Light Controls */}
        <div className="space-y-6">
          <div className="glass-panel p-4">
            <h2 className="text-lg font-semibold text-foreground mb-4">Traffic Light Controls</h2>
            <TrafficLightsGrid />
          </div>
        </div>
      </div>
      
      {/* Camera Feeds */}
      <div className="glass-panel p-6">
        <h2 className="text-lg font-semibold text-foreground mb-4">Live Camera Feeds</h2>
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
          {cameraFeeds.map((feed, index) => (
            <CameraFeed key={index} {...feed} />
          ))}
        </div>
      </div>
      
      {/* Problem Statement Reference */}
      <div className="glass-panel p-6">
        <h2 className="text-lg font-semibold text-foreground mb-4">Project Information</h2>
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
          <div className="space-y-4">
            <div>
              <h3 className="text-sm font-medium text-primary mb-2">Problem Statement ID</h3>
              <p className="text-2xl font-bold text-foreground">25050</p>
            </div>
            <div>
              <h3 className="text-sm font-medium text-primary mb-2">Title</h3>
              <p className="text-foreground">Smart Traffic Management System for Urban Congestion</p>
            </div>
            <div>
              <h3 className="text-sm font-medium text-primary mb-2">Organization</h3>
              <p className="text-muted-foreground">Government of Odisha - Electronics & IT Department</p>
            </div>
          </div>
          <div className="space-y-4">
            <div>
              <h3 className="text-sm font-medium text-primary mb-2">Description</h3>
              <p className="text-muted-foreground text-sm">
                Design an AI-based traffic management system to optimize signal timings and reduce congestion in urban areas. 
                The system should analyze real-time traffic data from cameras and IoT sensors to predict and mitigate bottlenecks.
              </p>
            </div>
            <div>
              <h3 className="text-sm font-medium text-primary mb-2">Expected Outcome</h3>
              <p className="text-muted-foreground text-sm">
                A software prototype reducing average commute time by 10% in a simulated urban environment, 
                with a dashboard for traffic authorities to monitor and control signals.
              </p>
            </div>
          </div>
          <div className="space-y-4">
            <div>
              <h3 className="text-sm font-medium text-primary mb-2">Technical Feasibility</h3>
              <p className="text-muted-foreground text-sm">
                Uses computer vision (e.g., OpenCV) and reinforcement learning for traffic prediction, 
                integrated with existing traffic camera networks.
              </p>
            </div>
            <div>
              <h3 className="text-sm font-medium text-primary mb-2">System Status</h3>
              <div className="flex items-center space-x-2">
                <Zap className="w-4 h-4 text-success" />
                <span className="text-success font-medium">AI Optimization Active</span>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};
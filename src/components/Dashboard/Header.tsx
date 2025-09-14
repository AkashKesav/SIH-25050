import React from 'react';
import { Activity, Settings, Bell, User } from 'lucide-react';
import { Button } from '@/components/ui/button';

export const DashboardHeader = () => {
  return (
    <header className="glass-panel backdrop-blur-md border-b border-glass-border p-4 mb-6">
      <div className="flex items-center justify-between">
        <div className="flex items-center space-x-4">
          <div className="flex items-center space-x-3">
            <div className="w-8 h-8 rounded-full bg-gradient-primary flex items-center justify-center glow-effect">
              <Activity className="w-4 h-4 text-primary-foreground" />
            </div>
            <div>
              <h1 className="text-xl font-bold text-foreground">Traffic Management System</h1>
              <p className="text-sm text-muted-foreground">Smart India Hackathon 2025 - Problem Statement 25050</p>
            </div>
          </div>
        </div>
        
        <div className="flex items-center space-x-3">
          <div className="flex items-center space-x-2 px-3 py-1.5 rounded-full bg-success/20 border border-success/30">
            <div className="w-2 h-2 rounded-full bg-success animate-pulse"></div>
            <span className="text-sm text-success font-medium">System Active</span>
          </div>
          
          <Button variant="ghost" size="icon" className="hover:bg-glass-hover">
            <Bell className="w-4 h-4" />
          </Button>
          
          <Button variant="ghost" size="icon" className="hover:bg-glass-hover">
            <Settings className="w-4 h-4" />
          </Button>
          
          <Button variant="ghost" size="icon" className="hover:bg-glass-hover">
            <User className="w-4 h-4" />
          </Button>
        </div>
      </div>
    </header>
  );
};
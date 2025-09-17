import React, { useState, useEffect } from 'react';
import { TrendingUp, Clock, Car, AlertTriangle, Brain, RefreshCw } from 'lucide-react';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card';
import { Button } from '@/components/ui/button';
import { trafficAPI } from '@/lib/api';

interface TrafficPrediction {
  hour: string;
  predicted_vehicles: number;
  predicted_speed: number;
  congestion_level: 'low' | 'medium' | 'high';
}

interface PredictionData {
  intersection_id: string;
  current_time: string;
  predictions: TrafficPrediction[];
  accuracy: number;
}

export const TrafficPrediction = ({ intersectionId }: { intersectionId: string }) => {
  const [predictionData, setPredictionData] = useState<PredictionData | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    const fetch = async () => {
      try {
        setLoading(true);
        const data = await trafficAPI.getPredictions(intersectionId);
        setPredictionData(data);
        setError(null);
      } catch (err) {
        setError('Failed to fetch predictions');
        console.error('Prediction error:', err);
      } finally {
        setLoading(false);
      }
    };
    fetch();
  }, [intersectionId]);

  const fetchPredictions = async () => {
    try {
      setLoading(true);
      const data = await trafficAPI.getPredictions(intersectionId);
      setPredictionData(data);
      setError(null);
    } catch (err) {
      setError('Failed to fetch predictions');
      console.error('Prediction error:', err);
    } finally {
      setLoading(false);
    }
  };

  const getCongestionColor = (level: string) => {
    switch (level) {
      case 'high': return 'text-red-600 bg-red-50';
      case 'medium': return 'text-yellow-600 bg-yellow-50';
      case 'low': return 'text-green-600 bg-green-50';
      default: return 'text-gray-600 bg-gray-50';
    }
  };

  const getSpeedColor = (speed: number) => {
    if (speed < 20) return 'text-red-600';
    if (speed < 35) return 'text-yellow-600';
    return 'text-green-600';
  };

  if (loading) {
    return (
      <Card className="w-full">
        <CardHeader>
          <CardTitle className="flex items-center space-x-2">
            <Brain className="w-5 h-5" />
            <span>AI Traffic Predictions</span>
          </CardTitle>
        </CardHeader>
        <CardContent>
          <div className="flex items-center justify-center h-32">
            <RefreshCw className="w-6 h-6 animate-spin text-primary" />
          </div>
        </CardContent>
      </Card>
    );
  }

  if (error) {
    return (
      <Card className="w-full">
        <CardHeader>
          <CardTitle className="flex items-center space-x-2">
            <Brain className="w-5 h-5" />
            <span>AI Traffic Predictions</span>
          </CardTitle>
        </CardHeader>
        <CardContent>
          <div className="flex items-center space-x-2 text-red-600">
            <AlertTriangle className="w-4 h-4" />
            <span className="text-sm">{error}</span>
          </div>
        </CardContent>
      </Card>
    );
  }

  return (
    <Card className="w-full">
      <CardHeader>
        <div className="flex items-center justify-between">
          <div>
            <CardTitle className="flex items-center space-x-2">
              <Brain className="w-5 h-5 text-primary" />
              <span>AI Traffic Predictions</span>
            </CardTitle>
            <CardDescription>
              Intersection: {intersectionId} | Model Accuracy: {(predictionData?.accuracy || 0) * 100}%
            </CardDescription>
          </div>
          <Button 
            variant="outline" 
            size="sm"
            onClick={fetchPredictions}
            disabled={loading}
          >
            <RefreshCw className="w-4 h-4 mr-2" />
            Refresh
          </Button>
        </div>
      </CardHeader>
      <CardContent>
        <div className="space-y-4">
          {/* Current Status */}
          {predictionData?.predictions && predictionData.predictions.length > 0 && (
            <div className="grid grid-cols-1 md:grid-cols-3 gap-4 p-4 bg-muted/30 rounded-lg">
              <div className="flex items-center space-x-2">
                <Car className="w-4 h-4 text-blue-600" />
                <div>
                  <div className="text-sm font-medium">
                    {predictionData.predictions[0].predicted_vehicles} vehicles
                  </div>
                  <div className="text-xs text-muted-foreground">Current count</div>
                </div>
              </div>
              <div className="flex items-center space-x-2">
                <TrendingUp className={`w-4 h-4 ${getSpeedColor(predictionData.predictions[0].predicted_speed)}`} />
                <div>
                  <div className={`text-sm font-medium ${getSpeedColor(predictionData.predictions[0].predicted_speed)}`}>
                    {predictionData.predictions[0].predicted_speed} km/h
                  </div>
                  <div className="text-xs text-muted-foreground">Avg speed</div>
                </div>
              </div>
              <div className="flex items-center space-x-2">
                <Clock className="w-4 h-4 text-purple-600" />
                <div>
                  <div className="text-sm font-medium text-purple-600">
                    {predictionData.predictions[0].hour}
                  </div>
                  <div className="text-xs text-muted-foreground">Next update</div>
                </div>
              </div>
            </div>
          )}

          {/* Hourly Predictions */}
          <div className="space-y-3">
            <h4 className="text-sm font-medium text-foreground">24-Hour Forecast</h4>
            <div className="grid grid-cols-2 md:grid-cols-4 lg:grid-cols-6 gap-3">
              {predictionData?.predictions?.slice(0, 12).map((prediction, index) => (
                <div
                  key={index}
                  className={`p-3 rounded-lg border transition-all hover:shadow-sm ${
                    index === 0 ? 'bg-primary/10 border-primary/30' : 'bg-muted/20 border-muted/30'
                  }`}
                >
                  <div className="text-xs font-medium text-muted-foreground mb-1">
                    {prediction.hour}
                  </div>
                  <div className="space-y-1">
                    <div className="flex items-center justify-between">
                      <Car className="w-3 h-3 text-blue-500" />
                      <span className="text-xs font-medium">{prediction.predicted_vehicles}</span>
                    </div>
                    <div className="flex items-center justify-between">
                      <TrendingUp className={`w-3 h-3 ${getSpeedColor(prediction.predicted_speed)}`} />
                      <span className={`text-xs font-medium ${getSpeedColor(prediction.predicted_speed)}`}>
                        {prediction.predicted_speed}
                      </span>
                    </div>
                    <div className={`text-xs px-2 py-1 rounded-full text-center ${getCongestionColor(prediction.congestion_level)}`}>
                      {prediction.congestion_level}
                    </div>
                  </div>
                </div>
              ))}
            </div>
          </div>

          {/* Peak Hours Warning */}
          {predictionData?.predictions?.some(p => p.congestion_level === 'high') && (
            <div className="flex items-center space-x-2 p-3 bg-yellow-50 border border-yellow-200 rounded-lg">
              <AlertTriangle className="w-4 h-4 text-yellow-600" />
              <div className="text-sm text-yellow-800">
                High congestion predicted during rush hours. AI optimization recommended.
              </div>
            </div>
          )}
        </div>
      </CardContent>
    </Card>
  );
};
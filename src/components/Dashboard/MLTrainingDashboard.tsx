import React, { useState } from 'react';
import { Brain, Play, BarChart3, CheckCircle, AlertCircle, Clock, Settings, Upload } from 'lucide-react';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card';
import { Button } from '@/components/ui/button';
import { Badge } from '@/components/ui/badge';
import { Tabs, TabsContent, TabsList, TabsTrigger } from '@/components/ui/tabs';
import { Alert, AlertDescription } from '@/components/ui/alert';

interface TrainingStatus {
  is_trained: boolean;
  models_available: {
    lstm_model: boolean;
    rf_model: boolean;
    scaler: boolean;
  };
  last_training: string;
}

interface TrainingReport {
  training_date: string;
  data_points: number;
  training_period: string;
  lstm_results: {
    train_loss: number;
    test_loss: number;
  };
  random_forest_results: any;
  sumo_validation: any;
  model_paths: {
    lstm_model: string;
    rf_model: string;
    scaler: string;
  };
}

export const MLTrainingDashboard = () => {
  const [trainingStatus, setTrainingStatus] = useState<TrainingStatus | null>(null);
  const [trainingReport, setTrainingReport] = useState<TrainingReport | null>(null);
  const [isTraining, setIsTraining] = useState(false);
  const [trainingDays, setTrainingDays] = useState(30);
  const [error, setError] = useState<string | null>(null);

  const fetchTrainingStatus = async () => {
    try {
      const response = await fetch('http://localhost:8000/api/ml/model-status');
      const data = await response.json();
      setTrainingStatus(data);
    } catch (err) {
      setError('Failed to fetch training status');
    }
  };

  const startTraining = async () => {
    try {
      setIsTraining(true);
      setError(null);
      
      const response = await fetch(`http://localhost:8000/api/ml/train?days=${trainingDays}`, {
        method: 'POST'
      });
      
      const data = await response.json();
      setTrainingReport(data.training_report);
      
      // Refresh status
      await fetchTrainingStatus();
      
    } catch (err) {
      setError('Training failed');
      console.error('Training error:', err);
    } finally {
      setIsTraining(false);
    }
  };

  const collectData = async () => {
    try {
      const response = await fetch(`http://localhost:8000/api/ml/collect-data?days=${trainingDays}`, {
        method: 'POST'
      });
      
      const data = await response.json();
      alert(`Data collection completed! Collected ${data.data_points} data points.`);
      
    } catch (err) {
      setError('Data collection failed');
    }
  };

  React.useEffect(() => {
    fetchTrainingStatus();
  }, []);

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div>
          <h2 className="text-2xl font-bold text-foreground">Machine Learning Training</h2>
          <p className="text-muted-foreground">Train traffic prediction models with real-world data</p>
        </div>
        <div className="flex items-center space-x-2">
          <Button variant="outline" onClick={fetchTrainingStatus}>
            <Settings className="w-4 h-4 mr-2" />
            Refresh Status
          </Button>
        </div>
      </div>

      {/* Training Status */}
      {trainingStatus && (
        <Card>
          <CardHeader>
            <CardTitle className="flex items-center space-x-2">
              <Brain className="w-5 h-5 text-primary" />
              <span>Model Status</span>
            </CardTitle>
          </CardHeader>
          <CardContent>
            <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
              <div className="text-center p-4 bg-muted/20 rounded-lg">
                <div className={`text-2xl font-bold ${trainingStatus.is_trained ? 'text-green-600' : 'text-orange-600'}`}>
                  {trainingStatus.is_trained ? 'Trained' : 'Not Trained'}
                </div>
                <div className="text-sm text-muted-foreground">Overall Status</div>
              </div>
              <div className="text-center p-4 bg-muted/20 rounded-lg">
                <div className={`text-2xl font-bold ${trainingStatus.models_available.lstm_model ? 'text-green-600' : 'text-red-600'}`}>
                  {trainingStatus.models_available.lstm_model ? '✓' : '✗'}
                </div>
                <div className="text-sm text-muted-foreground">LSTM Model</div>
              </div>
              <div className="text-center p-4 bg-muted/20 rounded-lg">
                <div className={`text-2xl font-bold ${trainingStatus.models_available.rf_model ? 'text-green-600' : 'text-red-600'}`}>
                  {trainingStatus.models_available.rf_model ? '✓' : '✗'}
                </div>
                <div className="text-sm text-muted-foreground">Random Forest</div>
              </div>
              <div className="text-center p-4 bg-muted/20 rounded-lg">
                <div className={`text-2xl font-bold ${trainingStatus.models_available.scaler ? 'text-green-600' : 'text-red-600'}`}>
                  {trainingStatus.models_available.scaler ? '✓' : '✗'}
                </div>
                <div className="text-sm text-muted-foreground">Scaler</div>
              </div>
            </div>
          </CardContent>
        </Card>
      )}

      {/* Training Controls */}
      <Card>
        <CardHeader>
          <CardTitle>Training Configuration</CardTitle>
          <CardDescription>Configure and start ML model training</CardDescription>
        </CardHeader>
        <CardContent>
          <div className="flex items-center space-x-4">
            <div className="flex items-center space-x-2">
              <label className="text-sm font-medium">Training Days:</label>
              <select 
                value={trainingDays} 
                onChange={(e) => setTrainingDays(Number(e.target.value))}
                className="px-3 py-1 border rounded-md"
              >
                <option value={7}>7 days</option>
                <option value={14}>14 days</option>
                <option value={30}>30 days</option>
                <option value={60}>60 days</option>
              </select>
            </div>
            <Button 
              onClick={collectData}
              disabled={isTraining}
              variant="outline"
            >
              <Upload className="w-4 h-4 mr-2" />
              Collect Data
            </Button>
            <Button 
              onClick={startTraining}
              disabled={isTraining}
            >
              {isTraining ? (
                <>
                  <Brain className="w-4 h-4 mr-2 animate-pulse" />
                  Training...
                </>
              ) : (
                <>
                  <Play className="w-4 h-4 mr-2" />
                  Start Training
                </>
              )}
            </Button>
          </div>
          
          {error && (
            <Alert className="mt-4">
              <AlertCircle className="h-4 w-4" />
              <AlertDescription>{error}</AlertDescription>
            </Alert>
          )}
        </CardContent>
      </Card>

      {/* Training Results */}
      {trainingReport && (
        <Tabs defaultValue="overview" className="w-full">
          <TabsList>
            <TabsTrigger value="overview">Overview</TabsTrigger>
            <TabsTrigger value="lstm">LSTM Results</TabsTrigger>
            <TabsTrigger value="validation">SUMO Validation</TabsTrigger>
          </TabsList>
          
          <TabsContent value="overview" className="space-y-4">
            <Card>
              <CardHeader>
                <CardTitle>Training Summary</CardTitle>
              </CardHeader>
              <CardContent>
                <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
                  <div className="text-center p-4 bg-green-50 rounded-lg">
                    <div className="text-2xl font-bold text-green-600">
                      {trainingReport.data_points.toLocaleString()}
                    </div>
                    <div className="text-sm text-green-800">Data Points</div>
                  </div>
                  <div className="text-center p-4 bg-blue-50 rounded-lg">
                    <div className="text-2xl font-bold text-blue-600">
                      {trainingReport.training_period}
                    </div>
                    <div className="text-sm text-blue-800">Training Period</div>
                  </div>
                  <div className="text-center p-4 bg-purple-50 rounded-lg">
                    <div className="text-2xl font-bold text-purple-600">
                      {new Date(trainingReport.training_date).toLocaleDateString()}
                    </div>
                    <div className="text-sm text-purple-800">Last Training</div>
                  </div>
                </div>
              </CardContent>
            </Card>
          </TabsContent>
          
          <TabsContent value="lstm" className="space-y-4">
            <Card>
              <CardHeader>
                <CardTitle>LSTM Model Performance</CardTitle>
              </CardHeader>
              <CardContent>
                <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                  <div className="text-center p-4 bg-red-50 rounded-lg">
                    <div className="text-2xl font-bold text-red-600">
                      {trainingReport.lstm_results.train_loss.toFixed(4)}
                    </div>
                    <div className="text-sm text-red-800">Training Loss</div>
                  </div>
                  <div className="text-center p-4 bg-orange-50 rounded-lg">
                    <div className="text-2xl font-bold text-orange-600">
                      {trainingReport.lstm_results.test_loss.toFixed(4)}
                    </div>
                    <div className="text-sm text-orange-800">Test Loss</div>
                  </div>
                </div>
                
                <div className="mt-4">
                  <h4 className="font-medium mb-2">Model Files</h4>
                  <div className="space-y-2">
                    <div className="flex items-center justify-between p-2 bg-muted/20 rounded">
                      <span className="text-sm">LSTM Model</span>
                      <Badge variant={trainingReport.model_paths.lstm_model ? "default" : "secondary"}>
                        {trainingReport.model_paths.lstm_model ? "Available" : "Not Found"}
                      </Badge>
                    </div>
                    <div className="flex items-center justify-between p-2 bg-muted/20 rounded">
                      <span className="text-sm">Random Forest Model</span>
                      <Badge variant={trainingReport.model_paths.rf_model ? "default" : "secondary"}>
                        {trainingReport.model_paths.rf_model ? "Available" : "Not Found"}
                      </Badge>
                    </div>
                    <div className="flex items-center justify-between p-2 bg-muted/20 rounded">
                      <span className="text-sm">Feature Scaler</span>
                      <Badge variant={trainingReport.model_paths.scaler ? "default" : "secondary"}>
                        {trainingReport.model_paths.scaler ? "Available" : "Not Found"}
                      </Badge>
                    </div>
                  </div>
                </div>
              </CardContent>
            </Card>
          </TabsContent>
          
          <TabsContent value="validation" className="space-y-4">
            <Card>
              <CardHeader>
                <CardTitle>SUMO Validation Results</CardTitle>
              </CardHeader>
              <CardContent>
                {trainingReport.sumo_validation ? (
                  <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
                    <div className="text-center p-4 bg-green-50 rounded-lg">
                      <div className="text-2xl font-bold text-green-600">
                        {trainingReport.sumo_validation.vehicle_mae?.toFixed(2) || 'N/A'}
                      </div>
                      <div className="text-sm text-green-800">Vehicle MAE</div>
                    </div>
                    <div className="text-center p-4 bg-blue-50 rounded-lg">
                      <div className="text-2xl font-bold text-blue-600">
                        {trainingReport.sumo_validation.speed_mae?.toFixed(2) || 'N/A'}
                      </div>
                      <div className="text-sm text-blue-800">Speed MAE</div>
                    </div>
                    <div className="text-center p-4 bg-purple-50 rounded-lg">
                      <div className="text-2xl font-bold text-purple-600">
                        {((trainingReport.sumo_validation.congestion_accuracy || 0) * 100).toFixed(1)}%
                      </div>
                      <div className="text-sm text-purple-800">Congestion Accuracy</div>
                    </div>
                  </div>
                ) : (
                  <Alert>
                    <AlertCircle className="h-4 w-4" />
                    <AlertDescription>
                      No SUMO validation results available. Run validation tests to see model performance.
                    </AlertDescription>
                  </Alert>
                )}
              </CardContent>
            </Card>
          </TabsContent>
        </Tabs>
      )}
    </div>
  );
};
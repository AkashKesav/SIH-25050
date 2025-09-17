import React, { useState, useRef } from 'react';
import { Camera, Upload, AlertTriangle, CheckCircle, Activity, Eye } from 'lucide-react';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card';
import { Button } from '@/components/ui/button';
import { Badge } from '@/components/ui/badge';
import { trafficAPI } from '@/lib/api';

interface AnalysisResult {
  intersection_id: string;
  vehicle_count: number;
  average_speed: number;
  congestion_level: 'low' | 'medium' | 'high';
  timestamp: string;
  analysis_method: string;
  confidence: number;
  density_map: {
    density_percentage: number;
    high_density_areas: number;
    average_density: number;
  };
  image_dimensions: {
    width: number;
    height: number;
  };
}

export const VisionAnalysis = ({ intersectionId }: { intersectionId: string }) => {
  const [analysisResult, setAnalysisResult] = useState<AnalysisResult | null>(null);
  const [analyzing, setAnalyzing] = useState(false);
  const [uploadedImage, setUploadedImage] = useState<string | null>(null);
  const fileInputRef = useRef<HTMLInputElement>(null);

  const handleImageUpload = async (event: React.ChangeEvent<HTMLInputElement>) => {
    const file = event.target.files?.[0];
    if (!file) return;

    try {
      setAnalyzing(true);
      
      // Convert to base64 for preview
      const reader = new FileReader();
      reader.onload = async (e) => {
        const imageData = e.target?.result as string;
        setUploadedImage(imageData);

        // Analyze the image
        const result = await trafficAPI.analyzeTrafficImage(imageData, intersectionId);
        setAnalysisResult(result);
      };
      reader.readAsDataURL(file);
    } catch (error) {
      console.error('Image analysis failed:', error);
    } finally {
      setAnalyzing(false);
    }
  };

  const handleFileSelect = () => {
    fileInputRef.current?.click();
  };

  const getCongestionColor = (level: string) => {
    switch (level) {
      case 'high': return 'bg-red-500';
      case 'medium': return 'bg-yellow-500';
      case 'low': return 'bg-green-500';
      default: return 'bg-gray-500';
    }
  };

  const getConfidenceColor = (confidence: number) => {
    if (confidence >= 0.9) return 'text-green-600';
    if (confidence >= 0.7) return 'text-yellow-600';
    return 'text-red-600';
  };

  return (
    <Card className="w-full">
      <CardHeader>
        <CardTitle className="flex items-center space-x-2">
          <Eye className="w-5 h-5 text-primary" />
          <span>Computer Vision Analysis</span>
        </CardTitle>
        <CardDescription>
          Upload traffic images for AI-powered vehicle detection and congestion analysis
        </CardDescription>
      </CardHeader>
      <CardContent>
        <div className="space-y-6">
          {/* Upload Section */}
          <div className="space-y-4">
            <div className="flex items-center justify-between">
              <h4 className="text-sm font-medium">Analyze Traffic Image</h4>
              <Button
                onClick={handleFileSelect}
                disabled={analyzing}
                className="flex items-center space-x-2"
              >
                {analyzing ? (
                  <>
                    <Activity className="w-4 h-4 animate-spin" />
                    <span>Analyzing...</span>
                  </>
                ) : (
                  <>
                    <Upload className="w-4 h-4" />
                    <span>Upload Image</span>
                  </>
                )}
              </Button>
            </div>
            
            <input
              ref={fileInputRef}
              type="file"
              accept="image/*"
              onChange={handleImageUpload}
              className="hidden"
            />

            {/* Image Preview */}
            {uploadedImage && (
              <div className="relative">
                <img
                  src={uploadedImage}
                  alt="Uploaded traffic scene"
                  className="w-full max-h-64 object-cover rounded-lg border"
                />
                {analyzing && (
                  <div className="absolute inset-0 bg-black/50 flex items-center justify-center rounded-lg">
                    <div className="text-white text-center">
                      <Activity className="w-8 h-8 animate-spin mx-auto mb-2" />
                      <span className="text-sm">AI Analyzing...</span>
                    </div>
                  </div>
                )}
              </div>
            )}
          </div>

          {/* Analysis Results */}
          {analysisResult && (
            <div className="space-y-4">
              <div className="flex items-center justify-between">
                <h4 className="text-sm font-medium">Analysis Results</h4>
                <div className="flex items-center space-x-2">
                  <span className="text-xs text-muted-foreground">Confidence:</span>
                  <span className={`text-xs font-medium ${getConfidenceColor(analysisResult.confidence)}`}>
                    {(analysisResult.confidence * 100).toFixed(1)}%
                  </span>
                </div>
              </div>

              {/* Key Metrics */}
              <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
                <div className="text-center p-3 bg-muted/20 rounded-lg">
                  <div className="text-2xl font-bold text-blue-600">
                    {analysisResult.vehicle_count}
                  </div>
                  <div className="text-xs text-muted-foreground">Vehicles Detected</div>
                </div>
                <div className="text-center p-3 bg-muted/20 rounded-lg">
                  <div className="text-2xl font-bold text-green-600">
                    {analysisResult.average_speed.toFixed(1)}
                  </div>
                  <div className="text-xs text-muted-foreground">Avg Speed (km/h)</div>
                </div>
                <div className="text-center p-3 bg-muted/20 rounded-lg">
                  <div className="text-2xl font-bold text-purple-600">
                    {analysisResult.density_map.density_percentage.toFixed(1)}%
                  </div>
                  <div className="text-xs text-muted-foreground">Density</div>
                </div>
                <div className="text-center p-3 bg-muted/20 rounded-lg">
                  <div className="text-2xl font-bold text-orange-600">
                    {analysisResult.density_map.high_density_areas}
                  </div>
                  <div className="text-xs text-muted-foreground">Hotspots</div>
                </div>
              </div>

              {/* Congestion Level */}
              <div className="flex items-center space-x-3 p-3 bg-muted/20 rounded-lg">
                <span className="text-sm font-medium">Congestion Level:</span>
                <Badge 
                  variant="secondary"
                  className={`${getCongestionColor(analysisResult.congestion_level)} text-white border-0`}
                >
                  {analysisResult.congestion_level.toUpperCase()}
                </Badge>
              </div>

              {/* Analysis Details */}
              <div className="space-y-2 text-sm">
                <div className="flex justify-between">
                  <span className="text-muted-foreground">Analysis Method:</span>
                  <span className="font-medium">{analysisResult.analysis_method}</span>
                </div>
                <div className="flex justify-between">
                  <span className="text-muted-foreground">Image Dimensions:</span>
                  <span className="font-medium">
                    {analysisResult.image_dimensions.width} × {analysisResult.image_dimensions.height}
                  </span>
                </div>
                <div className="flex justify-between">
                  <span className="text-muted-foreground">Average Density:</span>
                  <span className="font-medium">
                    {(analysisResult.density_map.average_density * 100).toFixed(1)}%
                  </span>
                </div>
                <div className="flex justify-between">
                  <span className="text-muted-foreground">Analysis Time:</span>
                  <span className="font-medium">
                    {new Date(analysisResult.timestamp).toLocaleTimeString()}
                  </span>
                </div>
              </div>

              {/* Status Indicator */}
              <div className="flex items-center space-x-2 p-3 bg-green-50 border border-green-200 rounded-lg">
                <CheckCircle className="w-4 h-4 text-green-600" />
                <span className="text-sm text-green-800">
                  Analysis completed successfully. Traffic data has been updated.
                </span>
              </div>
            </div>
          )}

          {/* Instructions */}
          {!analysisResult && !analyzing && (
            <div className="text-center py-8">
              <Camera className="w-12 h-12 text-muted-foreground mx-auto mb-4" />
              <h4 className="text-lg font-medium mb-2">Upload Traffic Image</h4>
              <p className="text-sm text-muted-foreground mb-4">
                Upload a traffic image to analyze vehicle count, speed, and congestion levels using AI.
              </p>
              <div className="text-xs text-muted-foreground space-y-1">
                <p>• Supported formats: JPG, PNG, WebP</p>
                <p>• Max file size: 10MB</p>
                <p>• Best results: Daytime traffic images</p>
              </div>
            </div>
          )}
        </div>
      </CardContent>
    </Card>
  );
};
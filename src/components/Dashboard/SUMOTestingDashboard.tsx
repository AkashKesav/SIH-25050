import React, { useState } from 'react';
import { Play, CheckCircle, AlertCircle, Clock, BarChart3, Settings, RefreshCw } from 'lucide-react';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card';
import { Button } from '@/components/ui/button';
import { Badge } from '@/components/ui/badge';
import { Tabs, TabsContent, TabsList, TabsTrigger } from '@/components/ui/tabs';
import { Alert, AlertDescription } from '@/components/ui/alert';

interface TestScenario {
  name: string;
  type: string;
  description: string;
}

interface TestResult {
  scenario_name: string;
  test_passed: boolean;
  performance_metrics: {
    overall_score: number;
    vehicle_accuracy: number;
    speed_accuracy: number;
    waiting_accuracy: number;
  };
  test_timestamp: string;
}

interface TestReport {
  test_timestamp: string;
  total_tests: number;
  passed_tests: number;
  failed_tests: number;
  success_rate: number;
  test_results: TestResult[];
  summary: {
    avg_performance_score: number;
    max_performance_score: number;
    min_performance_score: number;
    avg_optimization_improvement: number;
  };
}

export const SUMOTestingDashboard = () => {
  const [testScenarios, setTestScenarios] = useState<TestScenario[]>([]);
  const [testResults, setTestResults] = useState<TestResult[]>([]);
  const [isRunningTests, setIsRunningTests] = useState(false);
  const [selectedScenario, setSelectedScenario] = useState<string>('');
  const [error, setError] = useState<string | null>(null);
  const [testReport, setTestReport] = useState<TestReport | null>(null);

  const fetchTestScenarios = async () => {
    try {
      const response = await fetch('http://localhost:8000/api/testing/test-scenarios');
      const data = await response.json();
      setTestScenarios(data.scenarios);
    } catch (err) {
      setError('Failed to fetch test scenarios');
    }
  };

  const runSingleTest = async (scenarioName: string) => {
    try {
      setIsRunningTests(true);
      setError(null);
      
      const response = await fetch('http://localhost:8000/api/testing/run-single-test', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({ scenario_name }),
      });
      
      const data = await response.json();
      setTestResults([data.test_result]);
      
    } catch (err) {
      setError('Test execution failed');
    } finally {
      setIsRunningTests(false);
    }
  };

  const runAllTests = async () => {
    try {
      setIsRunningTests(true);
      setError(null);
      
      const response = await fetch('http://localhost:8000/api/testing/run-all-tests', {
        method: 'POST',
      });
      
      const data = await response.json();
      setTestReport(data.test_report);
      setTestResults(data.test_report.test_results);
      
    } catch (err) {
      setError('Test suite execution failed');
    } finally {
      setIsRunningTests(false);
    }
  };

  const validateMLModel = async () => {
    try {
      setIsRunningTests(true);
      setError(null);
      
      const response = await fetch('http://localhost:8000/api/testing/validate-ml-model', {
        method: 'POST',
      });
      
      const data = await response.json();
      alert(`ML Model Validation Complete!\nOverall Score: ${(data.validation_report.model_performance.overall_score * 100).toFixed(1)}%`);
      
    } catch (err) {
      setError('ML validation failed');
    } finally {
      setIsRunningTests(false);
    }
  };

  React.useEffect(() => {
    fetchTestScenarios();
  }, []);

  const getScoreColor = (score: number) => {
    if (score >= 0.8) return 'text-green-600';
    if (score >= 0.6) return 'text-yellow-600';
    return 'text-red-600';
  };

  const getScoreBadge = (score: number) => {
    if (score >= 0.8) return 'default';
    if (score >= 0.6) return 'secondary';
    return 'destructive';
  };

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div>
          <h2 className="text-2xl font-bold text-foreground">SUMO Testing Framework</h2>
          <p className="text-muted-foreground">Test traffic scenarios with SUMO simulations</p>
        </div>
        <div className="flex items-center space-x-2">
          <Button variant="outline" onClick={fetchTestScenarios}>
            <RefreshCw className="w-4 h-4 mr-2" />
            Refresh
          </Button>
        </div>
      </div>

      {/* Test Controls */}
      <Card>
        <CardHeader>
          <CardTitle>Test Execution</CardTitle>
          <CardDescription>Run comprehensive test suite or individual scenarios</CardDescription>
        </CardHeader>
        <CardContent>
          <div className="flex flex-wrap items-center gap-4">
            <div className="flex items-center space-x-2">
              <label className="text-sm font-medium">Scenario:</label>
              <select 
                value={selectedScenario} 
                onChange={(e) => setSelectedScenario(e.target.value)}
                className="px-3 py-1 border rounded-md"
              >
                <option value="">Select a scenario...</option>
                {testScenarios.map((scenario) => (
                  <option key={scenario.name} value={scenario.name}>
                    {scenario.name}
                  </option>
                ))}
              </select>
            </div>
            <Button 
              onClick={() => selectedScenario && runSingleTest(selectedScenario)}
              disabled={!selectedScenario || isRunningTests}
              variant="outline"
            >
              <Play className="w-4 h-4 mr-2" />
              Run Single Test
            </Button>
            <Button 
              onClick={runAllTests}
              disabled={isRunningTests}
            >
              {isRunningTests ? (
                <>
                  <RefreshCw className="w-4 h-4 mr-2 animate-spin" />
                  Running Tests...
                </>
              ) : (
                <>
                  <BarChart3 className="w-4 h-4 mr-2" />
                  Run All Tests
                </>
              )}
            </Button>
            <Button 
              onClick={validateMLModel}
              disabled={isRunningTests}
              variant="outline"
            >
              <CheckCircle className="w-4 h-4 mr-2" />
              Validate ML Model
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

      {/* Test Results Summary */}
      {testReport && (
        <Card>
          <CardHeader>
            <CardTitle>Test Suite Summary</CardTitle>
          </CardHeader>
          <CardContent>
            <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
              <div className="text-center p-4 bg-blue-50 rounded-lg">
                <div className="text-2xl font-bold text-blue-600">
                  {testReport.total_tests}
                </div>
                <div className="text-sm text-blue-800">Total Tests</div>
              </div>
              <div className="text-center p-4 bg-green-50 rounded-lg">
                <div className="text-2xl font-bold text-green-600">
                  {testReport.passed_tests}
                </div>
                <div className="text-sm text-green-800">Passed</div>
              </div>
              <div className="text-center p-4 bg-red-50 rounded-lg">
                <div className="text-2xl font-bold text-red-600">
                  {testReport.failed_tests}
                </div>
                <div className="text-sm text-red-800">Failed</div>
              </div>
              <div className="text-center p-4 bg-purple-50 rounded-lg">
                <div className={`text-2xl font-bold ${testReport.success_rate >= 0.8 ? 'text-green-600' : testReport.success_rate >= 0.6 ? 'text-yellow-600' : 'text-red-600'}`}>
                  {(testReport.success_rate * 100).toFixed(1)}%
                </div>
                <div className="text-sm text-purple-800">Success Rate</div>
              </div>
            </div>
            
            {testReport.summary && (
              <div className="mt-4 grid grid-cols-1 md:grid-cols-3 gap-4">
                <div className="text-center p-3 bg-muted/20 rounded-lg">
                  <div className="text-lg font-bold text-foreground">
                    {testReport.summary.avg_performance_score.toFixed(3)}
                  </div>
                  <div className="text-xs text-muted-foreground">Avg Performance</div>
                </div>
                <div className="text-center p-3 bg-muted/20 rounded-lg">
                  <div className="text-lg font-bold text-foreground">
                    {testReport.summary.max_performance_score.toFixed(3)}
                  </div>
                  <div className="text-xs text-muted-foreground">Max Performance</div>
                </div>
                <div className="text-center p-3 bg-muted/20 rounded-lg">
                  <div className="text-lg font-bold text-foreground">
                    {testReport.summary.avg_optimization_improvement.toFixed(1)}%
                  </div>
                  <div className="text-xs text-muted-foreground">Avg Improvement</div>
                </div>
              </div>
            )}
          </CardContent>
        </Card>
      )}

      {/* Detailed Test Results */}
      {testResults.length > 0 && (
        <Card>
          <CardHeader>
            <CardTitle>Detailed Test Results</CardTitle>
          </CardHeader>
          <CardContent>
            <div className="space-y-4">
              {testResults.map((result, index) => (
                <div key={index} className="border rounded-lg p-4">
                  <div className="flex items-center justify-between mb-3">
                    <h4 className="font-medium">{result.scenario_name}</h4>
                    <div className="flex items-center space-x-2">
                      {result.test_passed ? (
                        <Badge className="bg-green-100 text-green-800">PASSED</Badge>
                      ) : (
                        <Badge className="bg-red-100 text-red-800">FAILED</Badge>
                      )}
                      <span className="text-xs text-muted-foreground">
                        {new Date(result.test_timestamp).toLocaleString()}
                      </span>
                    </div>
                  </div>
                  
                  {result.performance_metrics && (
                    <div className="grid grid-cols-1 md:grid-cols-4 gap-3">
                      <div className="text-center p-2 bg-muted/20 rounded">
                        <div className={`text-lg font-bold ${getScoreColor(result.performance_metrics.overall_score)}`}>
                          {(result.performance_metrics.overall_score * 100).toFixed(1)}%
                        </div>
                        <div className="text-xs text-muted-foreground">Overall Score</div>
                      </div>
                      <div className="text-center p-2 bg-muted/20 rounded">
                        <div className={`text-lg font-bold ${getScoreColor(result.performance_metrics.vehicle_accuracy)}`}>
                          {(result.performance_metrics.vehicle_accuracy * 100).toFixed(1)}%
                        </div>
                        <div className="text-xs text-muted-foreground">Vehicle Accuracy</div>
                      </div>
                      <div className="text-center p-2 bg-muted/20 rounded">
                        <div className={`text-lg font-bold ${getScoreColor(result.performance_metrics.speed_accuracy)}`}>
                          {(result.performance_metrics.speed_accuracy * 100).toFixed(1)}%
                        </div>
                        <div className="text-xs text-muted-foreground">Speed Accuracy</div>
                      </div>
                      <div className="text-center p-2 bg-muted/20 rounded">
                        <div className={`text-lg font-bold ${getScoreColor(result.performance_metrics.waiting_accuracy)}`}>
                          {(result.performance_metrics.waiting_accuracy * 100).toFixed(1)}%
                        </div>
                        <div className="text-xs text-muted-foreground">Waiting Accuracy</div>
                      </div>
                    </div>
                  )}
                </div>
              ))}
            </div>
          </CardContent>
        </Card>
      )}

      {/* Available Test Scenarios */}
      <Card>
        <CardHeader>
          <CardTitle>Available Test Scenarios</CardTitle>
          <CardDescription>Comprehensive test scenarios for different traffic conditions</CardDescription>
        </CardHeader>
        <CardContent>
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            {testScenarios.map((scenario, index) => (
              <div key={index} className="border rounded-lg p-4">
                <div className="flex items-center justify-between mb-2">
                  <h4 className="font-medium">{scenario.name}</h4>
                  <Badge variant="outline">{scenario.type}</Badge>
                </div>
                <p className="text-sm text-muted-foreground">{scenario.description}</p>
              </div>
            ))}
          </div>
        </CardContent>
      </Card>
    </div>
  );
};
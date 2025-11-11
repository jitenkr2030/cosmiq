import React, { useState, useEffect } from 'react';
import { useAuth } from '@/context/AuthContext';
import { chartService, predictionService } from '@/services/apiClient';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card';
import { Button } from '@/components/ui/button';
import { Link } from 'react-router-dom';

const Dashboard: React.FC = () => {
  const { user } = useAuth();
  const [charts, setCharts] = useState<any[]>([]);
  const [predictions, setPredictions] = useState<any[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const fetchData = async () => {
      try {
        const [chartsData, predictionsData] = await Promise.all([
          chartService.getUserCharts(),
          predictionService.getUserPredictions()
        ]);
        setCharts(chartsData);
        setPredictions(predictionsData);
      } catch (error) {
        console.error('Error fetching dashboard data:', error);
      } finally {
        setLoading(false);
      }
    };

    fetchData();
  }, []);

  const primaryChart = charts.find(chart => chart.is_primary);

  if (loading) {
    return (
      <div className="container mx-auto px-4 py-8">
        <div className="text-center">Loading...</div>
      </div>
    );
  }

  return (
    <div className="container mx-auto px-4 py-8">
      <div className="mb-8">
        <h1 className="text-3xl font-bold mb-2">Dashboard</h1>
        <p className="text-muted-foreground">
          Welcome back, {user?.full_name || user?.email}!
        </p>
      </div>

      <div className="grid md:grid-cols-2 lg:grid-cols-4 gap-6 mb-8">
        <Card>
          <CardHeader>
            <CardTitle>Birth Charts</CardTitle>
          </CardHeader>
          <CardContent>
            <div className="text-3xl font-bold">{charts.length}</div>
            <p className="text-sm text-muted-foreground">
              {primaryChart ? 'Primary chart set' : 'No primary chart'}
            </p>
          </CardContent>
        </Card>

        <Card>
          <CardHeader>
            <CardTitle>Predictions</CardTitle>
          </CardHeader>
          <CardContent>
            <div className="text-3xl font-bold">{predictions.length}</div>
            <p className="text-sm text-muted-foreground">
              Total predictions generated
            </p>
          </CardContent>
        </Card>

        <Card>
          <CardHeader>
            <CardTitle>Active Features</CardTitle>
          </CardHeader>
          <CardContent>
            <div className="text-3xl font-bold">4</div>
            <p className="text-sm text-muted-foreground">
              Charts, Predictions, Chat, Journal
            </p>
          </CardContent>
        </Card>

        <Card>
          <CardHeader>
            <CardTitle>Account Status</CardTitle>
          </CardHeader>
          <CardContent>
            <div className="text-3xl font-bold">✓</div>
            <p className="text-sm text-muted-foreground">
              Active and ready
            </p>
          </CardContent>
        </Card>
      </div>

      <div className="grid md:grid-cols-2 gap-6">
        <Card>
          <CardHeader>
            <CardTitle>Quick Actions</CardTitle>
            <CardDescription>
              Common tasks you might want to perform
            </CardDescription>
          </CardHeader>
          <CardContent className="space-y-2">
            {!primaryChart && (
              <Link to="/dashboard">
                <Button className="w-full">Create Birth Chart</Button>
              </Link>
            )}
            <Link to="/predictions">
              <Button variant="outline" className="w-full">Get New Prediction</Button>
            </Link>
            <Link to="/journal">
              <Button variant="outline" className="w-full">Write Journal Entry</Button>
            </Link>
            <Link to="/compatibility">
              <Button variant="outline" className="w-full">Compatibility Analysis</Button>
            </Link>
          </CardContent>
        </Card>

        <Card>
          <CardHeader>
            <CardTitle>Recent Activity</CardTitle>
            <CardDescription>
              Your latest predictions and charts
            </CardDescription>
          </CardHeader>
          <CardContent>
            {predictions.length > 0 ? (
              <div className="space-y-2">
                {predictions.slice(0, 3).map((prediction) => (
                  <div key={prediction.id} className="p-2 border rounded">
                    <div className="font-medium">{prediction.prediction_type}</div>
                    <div className="text-sm text-muted-foreground">
                      {prediction.time_frame} • {new Date(prediction.created_at).toLocaleDateString()}
                    </div>
                  </div>
                ))}
              </div>
            ) : (
              <p className="text-muted-foreground">No recent activity</p>
            )}
          </CardContent>
        </Card>
      </div>
    </div>
  );
};

export default Dashboard;
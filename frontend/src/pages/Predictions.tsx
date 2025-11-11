import React from 'react';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card';
import { Button } from '@/components/ui/button';
import { useAuth } from '@/context/AuthContext';

const Predictions: React.FC = () => {
  const { user } = useAuth();

  return (
    <div className="container mx-auto px-4 py-8">
      <div className="mb-8">
        <h1 className="text-3xl font-bold mb-2">Predictions</h1>
        <p className="text-muted-foreground">
          Get AI-powered astrological predictions for various life areas
        </p>
      </div>

      <div className="grid md:grid-cols-2 lg:grid-cols-3 gap-6">
        <Card>
          <CardHeader>
            <CardTitle>Career & Finance</CardTitle>
            <CardDescription>
              Insights about professional growth and financial opportunities
            </CardDescription>
          </CardHeader>
          <CardContent>
            <Button className="w-full">Get Career Prediction</Button>
          </CardContent>
        </Card>

        <Card>
          <CardHeader>
            <CardTitle>Relationships</CardTitle>
            <CardDescription>
              Guidance on love, partnerships, and social connections
            </CardDescription>
          </CardHeader>
          <CardContent>
            <Button className="w-full">Get Relationship Prediction</Button>
          </CardContent>
        </Card>

        <Card>
          <CardHeader>
            <CardTitle>Health & Wellness</CardTitle>
            <CardDescription>
              Insights about physical and mental well-being
            </CardDescription>
          </CardHeader>
          <CardContent>
            <Button className="w-full">Get Health Prediction</Button>
          </CardContent>
        </Card>

        <Card>
          <CardHeader>
            <CardTitle>Spiritual Growth</CardTitle>
            <CardDescription>
              Guidance on spiritual development and life purpose
            </CardDescription>
          </CardHeader>
          <CardContent>
            <Button className="w-full">Get Spiritual Prediction</Button>
          </CardContent>
        </Card>

        <Card>
          <CardHeader>
            <CardTitle>General Life Overview</CardTitle>
            <CardDescription>
              Comprehensive analysis of current life trends and themes
            </CardDescription>
          </CardHeader>
          <CardContent>
            <Button className="w-full">Get General Prediction</Button>
          </CardContent>
        </Card>

        <Card>
          <CardHeader>
            <CardTitle>Custom Prediction</CardTitle>
            <CardDescription>
              Focus on specific areas of your choice
            </CardDescription>
          </CardHeader>
          <CardContent>
            <Button className="w-full">Create Custom Prediction</Button>
          </CardContent>
        </Card>
      </div>
    </div>
  );
};

export default Predictions;
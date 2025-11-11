import React from 'react';
import { Link } from 'react-router-dom';
import { Button } from '@/components/ui/button';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card';

const Home: React.FC = () => {
  return (
    <div className="min-h-screen bg-gradient-to-br from-background to-muted">
      <div className="container mx-auto px-4 py-16">
        <div className="text-center mb-16">
          <h1 className="text-4xl md:text-6xl font-bold mb-6 bg-gradient-to-r from-primary to-primary/60 bg-clip-text text-transparent">
            Cosmiq
          </h1>
          <p className="text-xl text-muted-foreground mb-8 max-w-2xl mx-auto">
            Discover insights through the wisdom of astrology combined with modern AI. 
            Get personalized predictions, guidance, and self-awareness tools.
          </p>
          <div className="space-x-4">
            <Link to="/login">
              <Button size="lg">Get Started</Button>
            </Link>
            <Link to="/dashboard">
              <Button variant="outline" size="lg">View Dashboard</Button>
            </Link>
          </div>
        </div>

        <div className="grid md:grid-cols-2 lg:grid-cols-4 gap-6 mb-16">
          <Card>
            <CardHeader>
              <CardTitle>Birth Charts</CardTitle>
              <CardDescription>
                Calculate detailed astrological charts with precise astronomical data
              </CardDescription>
            </CardHeader>
            <CardContent>
              <div className="text-2xl mb-2">🌟</div>
              <p className="text-sm text-muted-foreground">
                Natal charts, transits, and progressions
              </p>
            </CardContent>
          </Card>

          <Card>
            <CardHeader>
              <CardTitle>AI Predictions</CardTitle>
              <CardDescription>
                ML-powered insights for career, relationships, health, and more
              </CardDescription>
            </CardHeader>
            <CardContent>
              <div className="text-2xl mb-2">🔮</div>
              <p className="text-sm text-muted-foreground">
                Personalized forecasts with confidence scores
              </p>
            </CardContent>
          </Card>

          <Card>
            <CardHeader>
              <CardTitle>AstroGPT Chat</CardTitle>
              <CardDescription>
                AI assistant specialized in astrological guidance
              </CardDescription>
            </CardHeader>
            <CardContent>
              <div className="text-2xl mb-2">🤖</div>
              <p className="text-sm text-muted-foreground">
                Get answers to your astrological questions
              </p>
            </CardContent>
          </Card>

          <Card>
            <CardHeader>
              <CardTitle>Journal & Analysis</CardTitle>
              <CardDescription>
                Track patterns and correlate with astrological influences
              </CardDescription>
            </CardHeader>
            <CardContent>
              <div className="text-2xl mb-2">📔</div>
              <p className="text-sm text-muted-foreground">
                Self-reflection with cosmic context
              </p>
            </CardContent>
          </Card>
        </div>

        <div className="text-center">
          <h2 className="text-3xl font-bold mb-8">How It Works</h2>
          <div className="grid md:grid-cols-3 gap-8">
            <div>
              <div className="text-3xl mb-4">1</div>
              <h3 className="text-xl font-semibold mb-2">Create Your Chart</h3>
              <p className="text-muted-foreground">
                Enter your birth details to generate your astrological chart
              </p>
            </div>
            <div>
              <div className="text-3xl mb-4">2</div>
              <h3 className="text-xl font-semibold mb-2">Get Insights</h3>
              <p className="text-muted-foreground">
                Receive AI-powered predictions and personalized guidance
              </p>
            </div>
            <div>
              <div className="text-3xl mb-4">3</div>
              <h3 className="text-xl font-semibold mb-2">Track & Learn</h3>
              <p className="text-muted-foreground">
                Journal your experiences and discover patterns over time
              </p>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};

export default Home;
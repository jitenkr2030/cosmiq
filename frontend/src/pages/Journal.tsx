import React from 'react';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card';
import { Button } from '@/components/ui/button';

const Journal: React.FC = () => {
  return (
    <div className="container mx-auto px-4 py-8">
      <div className="mb-8">
        <h1 className="text-3xl font-bold mb-2">Journal</h1>
        <p className="text-muted-foreground">
          Track your thoughts and experiences with astrological context
        </p>
      </div>

      <div className="grid md:grid-cols-2 gap-6">
        <Card>
          <CardHeader>
            <CardTitle>New Entry</CardTitle>
            <CardDescription>
              Write a new journal entry with astrological analysis
            </CardDescription>
          </CardHeader>
          <CardContent>
            <Button className="w-full">Create New Entry</Button>
          </CardContent>
        </Card>

        <Card>
          <CardHeader>
            <CardTitle>Recent Entries</CardTitle>
            <CardDescription>
              View and analyze your recent journal entries
            </CardDescription>
          </CardHeader>
          <CardContent>
            <Button variant="outline" className="w-full">View All Entries</Button>
          </CardContent>
        </Card>

        <Card>
          <CardHeader>
            <CardTitle>Mood Trends</CardTitle>
            <CardDescription>
              Track your emotional patterns over time
            </CardDescription>
          </CardHeader>
          <CardContent>
            <Button variant="outline" className="w-full">View Analytics</Button>
          </CardContent>
        </Card>

        <Card>
          <CardHeader>
            <CardTitle>Astrological Insights</CardTitle>
            <CardDescription>
              Discover correlations between cosmic events and your experiences
            </CardDescription>
          </CardHeader>
          <CardContent>
            <Button variant="outline" className="w-full">View Insights</Button>
          </CardContent>
        </Card>
      </div>
    </div>
  );
};

export default Journal;
import React from 'react';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card';
import { Button } from '@/components/ui/button';

const Compatibility: React.FC = () => {
  return (
    <div className="container mx-auto px-4 py-8">
      <div className="mb-8">
        <h1 className="text-3xl font-bold mb-2">Compatibility</h1>
        <p className="text-muted-foreground">
          Analyze astrological compatibility between charts
        </p>
      </div>

      <div className="grid md:grid-cols-2 gap-6">
        <Card>
          <CardHeader>
            <CardTitle>Romantic Compatibility</CardTitle>
            <CardDescription>
              Analyze compatibility for romantic relationships
            </CardDescription>
          </CardHeader>
          <CardContent>
            <Button className="w-full">Analyze Romantic Compatibility</Button>
          </CardContent>
        </Card>

        <Card>
          <CardHeader>
            <CardTitle>Friendship Compatibility</CardTitle>
            <CardDescription>
              Understand astrological dynamics in friendships
            </CardDescription>
          </CardHeader>
          <CardContent>
            <Button className="w-full">Analyze Friendship Compatibility</Button>
          </CardContent>
        </Card>

        <Card>
          <CardHeader>
            <CardTitle>Business Compatibility</CardTitle>
            <CardDescription>
              Assess professional partnerships and collaborations
            </CardDescription>
          </CardHeader>
          <CardContent>
            <Button className="w-full">Analyze Business Compatibility</Button>
          </CardContent>
        </Card>

        <Card>
          <CardHeader>
            <CardTitle>Family Compatibility</CardTitle>
            <CardDescription>
              Explore family dynamics and relationships
            </CardDescription>
          </CardHeader>
          <CardContent>
            <Button className="w-full">Analyze Family Compatibility</Button>
          </CardContent>
        </Card>
      </div>
    </div>
  );
};

export default Compatibility;
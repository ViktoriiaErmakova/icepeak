'use client';
import { Typography, Card } from 'antd';
import ProtectedRoute from '@/components/ProtectedRoute';
import MainLayout from '@/components/MainLayout';

const { Title } = Typography;

function EventsStatisticContent() {
  return (
    <MainLayout>
      <Card className="content-card">
        <Title level={2}>Events Statistic</Title>
        <p>Events statistics and analytics will be displayed here.</p>
      </Card>
    </MainLayout>
  );
}

export default function EventsStatisticPage() {
  return (
    <ProtectedRoute>
      <EventsStatisticContent />
    </ProtectedRoute>
  );
}

'use client';
import { Typography, Card, Space } from 'antd';

import ProtectedRoute from '@/components/ProtectedRoute';
import MainLayout from '@/components/MainLayout';

const { Title } = Typography;

function EventContent() {
  return (
    <MainLayout>
      <Card className="content-card">
        <Space direction="vertical" size="large" style={{ width: '100%' }}>
          <Title level={2}>Event Management</Title>
          <p>Event management functionality will be implemented here.</p>
        </Space>
      </Card>
    </MainLayout>
  );
}

export default function EventPage() {
  return (
    <ProtectedRoute>
      <EventContent />
    </ProtectedRoute>
  );
}

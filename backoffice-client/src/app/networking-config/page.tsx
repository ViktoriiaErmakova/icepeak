'use client';
import { Typography, Card } from 'antd';
import ProtectedRoute from '@/components/ProtectedRoute';
import MainLayout from '@/components/MainLayout';

const { Title } = Typography;

function NetworkingConfigContent() {
  return (
    <MainLayout>
      <Card className="content-card">
        <Title level={2}>Networking Configuration</Title>
        <p>Network configuration settings will be managed here.</p>
      </Card>
    </MainLayout>
  );
}

export default function NetworkingConfigPage() {
  return (
    <ProtectedRoute>
      <NetworkingConfigContent />
    </ProtectedRoute>
  );
}

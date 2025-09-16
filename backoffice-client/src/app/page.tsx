'use client';
import ProtectedRoute from '@/components/ProtectedRoute';
import MainLayout from '@/components/MainLayout';

export default function Home() {
  return (
    <ProtectedRoute>
      <MainLayout>
        <div>Loading...</div>
      </MainLayout>
    </ProtectedRoute>
  );
}

'use client';
import { Breadcrumb } from 'antd';
import { usePathname, useRouter } from 'next/navigation';
import { HomeOutlined } from '@ant-design/icons';

const routeLabels: Record<string, string> = {
  '/': 'Home',
  '/event': 'Event',
  '/events-statistic': 'Events Statistic',
  '/networking-config': 'Networking Config',
};

export default function Breadcrumbs() {
  const pathname = usePathname();
  const router = useRouter();

  const handleHomeClick = (e: React.MouseEvent) => {
    e.preventDefault();
    router.push('/');
  };

  const generateBreadcrumbs = () => {
    const paths = pathname.split('/').filter(Boolean);
    const breadcrumbs = [
      {
        title: (
          <span onClick={handleHomeClick} style={{ cursor: 'pointer' }}>
            <HomeOutlined />
          </span>
        ),
      },
    ];

    let currentPath = '';
    paths.forEach((path) => {
      currentPath += `/${path}`;
      const label =
        routeLabels[currentPath] ||
        path.charAt(0).toUpperCase() + path.slice(1);
      breadcrumbs.push({
        title: <span>{label}</span>,
      });
    });

    return breadcrumbs;
  };

  return (
    <Breadcrumb items={generateBreadcrumbs()} style={{ marginBottom: 16 }} />
  );
}

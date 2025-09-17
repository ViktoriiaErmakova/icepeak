'use client';
import { Menu, Layout } from 'antd';
import { useRouter, usePathname } from 'next/navigation';
import { DashboardOutlined, CalendarOutlined } from '@ant-design/icons';

const { Sider } = Layout;

const menuItems = [
  {
    key: '/',
    icon: <DashboardOutlined />,
    label: 'Dashboard',
  },
  {
    key: '/events',
    icon: <CalendarOutlined />,
    label: 'Events',
  },
];

export default function Sidebar() {
  const router = useRouter();
  const pathname = usePathname();

  const handleMenuClick = ({ key }: { key: string }) => {
    router.push(key);
  };

  return (
    <Sider
      width={250}
      className="custom-sidebar"
      style={{
        position: 'fixed',
        left: 0,
        top: 64, // Начинаем после хедера
        bottom: 0,
        zIndex: 1000,
        background: 'var(--sidebar-bg)',
        borderRight: '1px solid var(--sidebar-border)',
      }}
    >
      <Menu
        mode="inline"
        selectedKeys={[pathname]}
        items={menuItems}
        onClick={handleMenuClick}
        className="sidebar-menu"
        style={{
          background: 'transparent',
          border: 'none',
          height: '100%',
        }}
      />
    </Sider>
  );
}

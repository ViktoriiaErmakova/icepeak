'use client';
import { Menu, Button } from 'antd';
import { useRouter, usePathname } from 'next/navigation';
import {
  CalendarOutlined,
  BarChartOutlined,
  SettingOutlined,
  SunOutlined,
  MoonOutlined,
} from '@ant-design/icons';
import { useTheme } from '@/contexts/ThemeContext';

const menuItems = [
  {
    key: '/event',
    icon: <CalendarOutlined />,
    label: 'Event',
  },
  {
    key: '/events-statistic',
    icon: <BarChartOutlined />,
    label: 'Events Statistic',
  },
  {
    key: '/networking-config',
    icon: <SettingOutlined />,
    label: 'Networking Config',
  },
];

export default function Sidebar() {
  const router = useRouter();
  const pathname = usePathname();
  const { theme, toggleTheme } = useTheme();

  const handleMenuClick = ({ key }: { key: string }) => {
    router.push(key);
  };

  return (
    <div className="sidebar">
      <div className="sidebar-header">Backoffice</div>
      <Menu
        theme="dark"
        mode="inline"
        selectedKeys={[pathname]}
        items={menuItems}
        onClick={handleMenuClick}
        className="sidebar-menu"
      />
      <div className="sidebar-footer">
        <Button
          className="theme-toggle-btn"
          icon={theme === 'light' ? <MoonOutlined /> : <SunOutlined />}
          onClick={toggleTheme}
        >
          {theme === 'light' ? 'Dark Mode' : 'Light Mode'}
        </Button>
      </div>
    </div>
  );
}

'use client';
import { Menu, Layout } from 'antd';
import { useRouter, usePathname } from 'next/navigation';
import {
  DashboardOutlined,
  BarChartOutlined,
  MonitorOutlined,
  AppstoreOutlined,
  FormOutlined,
  UnorderedListOutlined,
  UserOutlined,
  FileTextOutlined,
  ExceptionOutlined,
  AccountBookOutlined,
  PictureOutlined,
} from '@ant-design/icons';

const { Sider } = Layout;

const menuItems = [
  {
    key: 'dashboard',
    icon: <DashboardOutlined />,
    label: 'Dashboard',
    children: [
      {
        key: '/',
        label: 'Overview',
      },
      {
        key: '/analytics',
        label: 'Analytics',
      },
      {
        key: '/reports',
        label: 'Reports',
      },
    ],
  },
  {
    key: '/analysis',
    icon: <BarChartOutlined />,
    label: 'Analysis',
  },
  {
    key: '/monitor',
    icon: <MonitorOutlined />,
    label: 'Monitor',
  },
  {
    key: 'workspace',
    icon: <AppstoreOutlined />,
    label: 'Workspace',
    children: [
      {
        key: '/workspace/projects',
        label: 'Projects',
      },
      {
        key: '/workspace/tasks',
        label: 'Tasks',
      },
    ],
  },
  {
    key: 'form',
    icon: <FormOutlined />,
    label: 'Form',
    children: [
      {
        key: '/form/basic',
        label: 'Basic Form',
      },
      {
        key: '/form/advanced',
        label: 'Advanced Form',
      },
    ],
  },
  {
    key: 'list',
    icon: <UnorderedListOutlined />,
    label: 'List',
    children: [
      {
        key: '/list/table',
        label: 'Table List',
      },
      {
        key: '/list/cards',
        label: 'Card List',
      },
    ],
  },
  {
    key: '/profile',
    icon: <UserOutlined />,
    label: 'Profile',
  },
  {
    key: '/result',
    icon: <FileTextOutlined />,
    label: 'Result',
  },
  {
    key: '/exception',
    icon: <ExceptionOutlined />,
    label: 'Exception',
  },
  {
    key: '/account',
    icon: <AccountBookOutlined />,
    label: 'Account',
  },
  {
    key: '/graphic-editor',
    icon: <PictureOutlined />,
    label: 'Graphic Editor',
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

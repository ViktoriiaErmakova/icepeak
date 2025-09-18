'use client';
import { ReactNode } from 'react';
import { Layout, Avatar, Button, Dropdown, Space } from 'antd';
import Image from 'next/image';
import Link from 'next/link';
import {
  UserOutlined,
  LogoutOutlined,
  SunOutlined,
  MoonOutlined,
} from '@ant-design/icons';
import { useAuth } from '@/contexts/AuthContext';
import { useTheme } from '@/contexts/ThemeContext';

import Sidebar from './Sidebar';

const { Header, Content } = Layout;

interface MainLayoutProps {
  children: ReactNode;
}

export default function MainLayout({ children }: MainLayoutProps) {
  const { logout } = useAuth();
  const { theme, toggleTheme } = useTheme();

  const userMenuItems = [
    {
      key: 'logout',
      icon: <LogoutOutlined />,
      label: 'Logout',
      onClick: logout,
    },
  ];

  return (
    <Layout style={{ minHeight: '100vh' }}>
      {/* Общий хедер для всего приложения */}
      <Header
        className="app-header"
        style={{ position: 'fixed', width: '100%', zIndex: 1001 }}
      >
        <div className="header-content">
          <div className="header-left">
            <Link
              href="/events"
              style={{ display: 'flex', alignItems: 'center' }}
            >
              <Image
                src="/icepeak logo.svg"
                alt="Icepeak Logo"
                width={120}
                height={40}
                style={{ filter: 'brightness(0) invert(1)', cursor: 'pointer' }} // Makes the logo white and clickable
              />
            </Link>
          </div>
          <div className="header-right">
            <Space size={16}>
              <span style={{ color: 'rgba(255, 255, 255, 0.65)' }}>
                IT Connect
              </span>
              <Button
                type="text"
                size="small"
                icon={theme === 'light' ? <MoonOutlined /> : <SunOutlined />}
                onClick={toggleTheme}
                style={{ color: 'white' }}
              />
              <Dropdown menu={{ items: userMenuItems }} placement="bottomRight">
                <Avatar
                  size={32}
                  icon={<UserOutlined />}
                  style={{ backgroundColor: '#87d068', cursor: 'pointer' }}
                />
              </Dropdown>
            </Space>
          </div>
        </div>
      </Header>

      <Layout style={{ marginTop: 64 }}>
        <Sidebar />
        <Content className="app-content" style={{ marginLeft: 250 }}>
          {children}
        </Content>
      </Layout>
    </Layout>
  );
}

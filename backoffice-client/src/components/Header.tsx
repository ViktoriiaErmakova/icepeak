'use client';
import { Dropdown, Avatar, Space } from 'antd';

import { UserOutlined, LogoutOutlined } from '@ant-design/icons';
import { useAuth } from '@/contexts/AuthContext';

export default function Header() {
  const { user, logout } = useAuth();

  const items = [
    {
      key: 'logout',
      icon: <LogoutOutlined />,
      label: 'Logout',
      onClick: logout,
    },
  ];

  return (
    <div className="header-wrapper">
      <div style={{ flex: 1 }} />
      <Dropdown menu={{ items }} placement="bottomRight">
        <Space style={{ cursor: 'pointer', padding: '0 16px' }}>
          <Avatar icon={<UserOutlined />} />
          <span style={{ color: 'var(--content-text)' }}>{user?.username}</span>
        </Space>
      </Dropdown>
    </div>
  );
}

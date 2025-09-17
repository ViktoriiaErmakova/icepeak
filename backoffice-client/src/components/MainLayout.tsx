'use client';
import { ReactNode } from 'react';

import Sidebar from './Sidebar';
import Breadcrumbs from './Breadcrumbs';
import Header from './Header';

interface MainLayoutProps {
  children: ReactNode;
}

export default function MainLayout({ children }: MainLayoutProps) {
  return (
    <>
      <Sidebar />
      <div className="content-wrapper">
        <div className="header-wrapper">
          <Breadcrumbs />
          <Header />
        </div>
        <div style={{ padding: '24px' }}>{children}</div>
      </div>
    </>
  );
}

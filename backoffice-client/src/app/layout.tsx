import type { Metadata } from 'next';
import { Geist, Geist_Mono } from 'next/font/google';
import { App, ConfigProvider } from 'antd';

import { AuthProvider } from '@/contexts/AuthContext';
import { ThemeProvider } from '@/contexts/ThemeContext';

import AuthRedirect from '@/components/AuthRedirect';

import './globals.css';
import '../styles/themes.css';

const geistSans = Geist({
  variable: '--font-geist-sans',
  subsets: ['latin'],
});

const geistMono = Geist_Mono({
  variable: '--font-geist-mono',
  subsets: ['latin'],
});

export const metadata: Metadata = {
  title: 'ICEPEAK',
  description: 'IT Connect Backoffice Application',
  icons: {
    icon: '/ava bot.png',
  },
};

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  // Suppress React 19 warnings for demo
  if (typeof window !== 'undefined') {
    const originalWarn = console.warn;
    const originalError = console.error;
    
    console.warn = (...args) => {
      if (args[0]?.includes?.('antd') || args[0]?.includes?.('React')) return;
      originalWarn(...args);
    };
    
    console.error = (...args) => {
      if (args[0]?.includes?.('antd') || args[0]?.includes?.('React')) return;
      originalError(...args);
    };
  }

  return (
    <html lang="en">
      <head>
        <link rel="icon" href="/ava bot.png" />
        <link rel="shortcut icon" href="/ava bot.png" />
      </head>
      <body className={`${geistSans.variable} ${geistMono.variable}`}>
        <ThemeProvider>
          <AuthProvider>
            <ConfigProvider
              theme={{
                cssVar: true,
              }}
              warning={{
                strict: false,
              }}
            >
              <App>
                <AuthRedirect />
                {children}
              </App>
            </ConfigProvider>
          </AuthProvider>
        </ThemeProvider>
      </body>
    </html>
  );
}

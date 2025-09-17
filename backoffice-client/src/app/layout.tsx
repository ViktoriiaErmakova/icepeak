import type { Metadata } from 'next';
import { Geist, Geist_Mono } from 'next/font/google';
import { App } from 'antd';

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
  title: 'Backoffice Client',
  description: 'IT Connect Backoffice Application',
};

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html lang="en">
      <body className={`${geistSans.variable} ${geistMono.variable}`}>
        <ThemeProvider>
          <AuthProvider>
            <App>
              <AuthRedirect />
              {children}
            </App>
          </AuthProvider>
        </ThemeProvider>
      </body>
    </html>
  );
}

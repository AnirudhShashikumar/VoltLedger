import type { Metadata } from 'next';
import type { ReactNode } from 'react';
import './globals.css';

export const metadata: Metadata = {
  title: 'VoltLedger | Application workspace',
  description: 'Electricity Bill Management System application workspace',
  icons: { icon: '/voltledger.svg' },
};

export default function RootLayout({
  children,
}: Readonly<{ children: ReactNode }>) {
  return (
    <html lang="en-IN" suppressHydrationWarning>
      <head>
        <script
          dangerouslySetInnerHTML={{
            __html:
              "(function(){try{var t=localStorage.getItem('voltledger.theme');if(t==='light'||t==='dark')document.documentElement.dataset.theme=t;var d=localStorage.getItem('voltledger.density');if(d==='compact')document.documentElement.dataset.density=d}catch{}})()",
          }}
        />
      </head>
      <body>{children}</body>
    </html>
  );
}

import type { Metadata } from 'next';
import './globals.css';

export const metadata: Metadata = {
  title: 'AI Weather Forecast Platform',
  description: 'An AI-Enabled Weather Forecast Web Platform with Real-Time and Historical Analysis',
};

export default function RootLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <html lang="en">
      <body>{children}</body>
    </html>
  );
}

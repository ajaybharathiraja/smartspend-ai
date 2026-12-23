import './globals.css'; import type { Metadata, Viewport } from 'next';
export const metadata: Metadata = { title: 'SmartSpend AI', description: 'Agentic AI personal expense tracker', manifest: '/manifest.json', icons: { icon: '/favicon.svg' } };
export const viewport: Viewport = { themeColor: '#14143C' };
export default function RootLayout({ children }: { children: React.ReactNode }) { return <html lang="en"><body>{children}</body></html> }

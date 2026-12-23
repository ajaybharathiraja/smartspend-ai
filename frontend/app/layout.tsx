import './globals.css'; import type { Metadata, Viewport } from 'next';
export const metadata: Metadata = { title: 'SmartSpend AI', description: 'Agentic AI personal expense tracker', manifest: '/manifest.json' };
export const viewport: Viewport = { themeColor: '#087f5b' };
export default function RootLayout({ children }: { children: React.ReactNode }) { return <html lang="en"><body>{children}</body></html> }

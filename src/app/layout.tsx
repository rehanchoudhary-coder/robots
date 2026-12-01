import type { Metadata } from 'next';
import './globals.css';

export const metadata: Metadata = {
  title: 'Robosim',
  description:
    'Robosim is an advanced 3D robotics simulation and AI-driven robot design platform powered by Webots. Design custom mobile robots, configure 3D environments, and simulate physics and kinematics in real-time.',
  keywords: ['Robosim', 'robotics', 'simulator', '3D simulation', 'Webots', 'robot builder', 'AI robotics'],
};

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html lang="en" className="scroll-smooth">
      <head>
        <link rel="preconnect" href="https://fonts.googleapis.com" />
        <link rel="preconnect" href="https://fonts.gstatic.com" crossOrigin="anonymous" />
        <link
          rel="icon"
          href="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 32 32'%3E%3Crect width='32' height='32' rx='9' fill='%2306192f'/%3E%3Ctext x='50%25' y='54%25' dominant-baseline='middle' text-anchor='middle' fill='%2300f0ff' font-size='18' font-weight='800' font-family='Inter,sans-serif'%3ER%3C/text%3E%3C/svg%3E"
          type="image/svg+xml"
        />
        <link rel="manifest" href="/manifest.json" />
        <meta name="theme-color" content="#070c14" />
      </head>
      <body
        className="antialiased bg-[#070c14] text-slate-100"
        style={{
          background: '#070c14',
          fontFamily: "'Inter', 'Helvetica Neue', Helvetica, Arial, sans-serif",
        }}
      >
        {children}
      </body>
    </html>
  );
}

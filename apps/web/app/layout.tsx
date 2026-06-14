import type { Metadata } from "next";

import "./globals.css";

export const metadata: Metadata = {
  title: "Neue Academy",
  description: "Automated interactive lessons from a single video.",
};

export default function RootLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <html lang="en" suppressHydrationWarning>
      <body className="min-h-screen antialiased">{children}</body>
    </html>
  );
}
